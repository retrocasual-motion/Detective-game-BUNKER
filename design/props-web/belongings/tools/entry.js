// Вход сборки: модели вещей + короб. evbox.js — из ветки claude/desk-handoff, путь подставить до её слияния (esbuild --alias:evbox=…).
export * from '../things3d.js';
export { buildEvBox } from 'evbox';
export { book } from '../../books/books3d.js';
export { notebook, phrasebook, envelope } from '../flat3d.js';
