import { describe, expect, it } from 'vitest';
import { canKeepalive, readMe } from './api.ts';

describe('canKeepalive', () => {
  it('считает предел 64 КБ в байтах: 40 000 кириллических символов — слишком много', () => {
    expect(canKeepalive('ж'.repeat(40_000))).toBe(false);
  });
  it('небольшое состояние можно слать с keepalive', () => {
    expect(canKeepalive('{"view":"desk"}')).toBe(true);
  });
});

describe('readMe (RV-60)', () => {
  it('JSON сервера — кто играет', () => {
    expect(readMe('{"auth":"off"}')).toEqual({ auth: 'off' });
    expect(readMe('{"auth":"link","email":"a@b.c"}')).toEqual({ auth: 'link', email: 'a@b.c' });
  });
  it('страница прокси или чужой JSON — null (игра повторит, а не зависнет)', () => {
    expect(readMe('<!doctype html><title>502</title>')).toBeNull();
    expect(readMe('{"error":"x"}')).toBeNull();
    expect(readMe('null')).toBeNull();
  });
});
