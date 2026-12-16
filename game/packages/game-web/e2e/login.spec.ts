import { test as base } from '@playwright/test';
import { expect } from './fixtures.ts';

/** Исходящая почта сервера (только в разработке): письма автотестам вместо Mailpit. */
interface Out {
  to: string;
  subject: string;
  text: string;
  html: string;
}

// Переписан (T-62, правка автора 16.12: «письмо от бюро самое первое при входе — не оформлено»):
// прежде первым шло письмо игры «Вход в дело», а письмо бюро — вторым, после входа.
base(
  'вход по ссылке: почта → письмо бюро на бланке → «Открыть дело» → дело; второго письма нет',
  async ({ browser }) => {
    const email = `new-${Date.now()}@bunker.test`;
    const ctx = await browser.newContext();
    const page = await ctx.newPage();
    await page.goto('/');
    await expect(page.getByTestId('login')).toBeVisible();
    await expect(page.getByTestId('room')).toHaveCount(0);
    await page.getByTestId('login-email').fill(email);
    await page.getByTestId('login-send').click();
    await expect(page.getByTestId('login-sent')).toContainText(email);

    const outbox = async () => (await (await page.request.get('/api/dev/outbox')).json()) as Out[];
    // Новой почте — одно письмо: бюро о возобновлении дела (01), бланком; ссылка входа — на кнопке.
    const letter = (await outbox()).findLast((l) => l.to === email);
    expect(letter?.subject).toContain('возобновление');
    expect(letter?.text).toContain('Вы назначены независимым специалистом');
    expect(letter?.html).toMatch(
      /<a href="[^"]+\/api\/login\/verify\?token=[^"]+"[^>]*>ОТКРЫТЬ ДЕЛО<\/a>/,
    );
    expect(letter?.html).toContain('ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ');
    const link = /http:\/\/\S+\/api\/login\/verify\?token=\S+/.exec(letter?.text ?? '')?.[0];
    if (!link) throw new Error('нет ссылки');
    // Ссылка — страница с кнопкой «Войти» (R1-01: сканеры почты открывают ссылки сами).
    await page.goto(link);
    await page.getByRole('button', { name: 'Войти' }).click();
    await expect(page.getByTestId('main-menu')).toBeVisible();
    await page.getByTestId('menu-continue').click();
    await expect(page.getByTestId('room')).toBeVisible();

    // После входа второго письма нет: письмо бюро уже пришло.
    expect((await outbox()).filter((l) => l.to === email)).toHaveLength(1);

    // Кнопка письма уже открыта, игрок в этом браузере вошёл — она ведёт к делу.
    await page.goto(link);
    await expect(page.getByTestId('main-menu')).toBeVisible();

    // «Выйти» — снова экран входа; ссылка одноразовая — без входа по ней в дело не попасть.
    await page.getByTestId('menu-logout').click();
    await expect(page.getByTestId('login')).toBeVisible();
    await page.goto(link);
    await expect(page.locator('body')).toContainText('Ссылка не работает');
    await ctx.close();
  },
);
