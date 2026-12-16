import { describe, expect, it } from 'vitest';
import { HEAVY_MS, isSoftwareRenderer, skipTick } from './soft.ts';

describe('программная отрисовка (T-38)', () => {
  it('узнаёт отрисовку без видеокарты по её имени', () => {
    for (const name of [
      'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)',
      'Google SwiftShader',
      'llvmpipe (LLVM 15.0.7, 256 bits)',
      'ANGLE (Microsoft, Microsoft Basic Render Driver Direct3D11 vs_5_0 ps_5_0, D3D11)',
      'Mesa softpipe',
      'Apple Software Renderer',
    ])
      expect(isSoftwareRenderer(name), name).toBe(true);
  });

  it('видеокарту — встроенную или отдельную — программной не считает', () => {
    for (const name of [
      'ANGLE (NVIDIA, NVIDIA GeForce RTX 5090 (0x00002B85) Direct3D11 vs_5_0 ps_5_0, D3D11)',
      'ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0, D3D11)',
      'ANGLE (AMD, AMD Radeon(TM) Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)',
      'Apple M2',
      'Mesa Intel(R) Xe Graphics (TGL GT2)',
      '',
    ])
      expect(isSoftwareRenderer(name), name).toBe(false);
  });
});

describe('такт без рисования после тяжёлого кадра (T-56)', () => {
  it('лёгкий кадр (следующий такт пришёл вовремя) — рисуем каждый такт', () => {
    expect(skipTick(1000, 1000 + 16.7)).toBe(false);
    expect(skipTick(1000, 1000 + HEAVY_MS)).toBe(false);
  });

  it('тяжёлый кадр — следующий такт без рисования', () => {
    expect(skipTick(1000, 1000 + 60)).toBe(true);
    expect(skipTick(1000, 1000 + HEAVY_MS + 1)).toBe(true);
  });

  it('два такта подряд не пропускаются: после пропуска кадр рисуется, сколько бы ни прошло', () => {
    expect(skipTick(0, 5000)).toBe(false);
  });
});
