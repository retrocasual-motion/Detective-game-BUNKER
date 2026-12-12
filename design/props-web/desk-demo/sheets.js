// sheets.js — листы дела в лёгкой странице (стол, осмотр в руках, доска). Файл пишет tools/lite_sheets.py по tools/lite_sheets.json: руками не править.
// file — картинка листа с прозрачностью по форме бумаги; normal — рельеф (ось y — вниз по картинке); shd, shw — тени по форме листа для стола и доски;
// px — размер картинки; wk — ширина листа в долях целого А4; md — поле тени стола в точках картинки; desk — место на столе: x, z, поворот.
export const SHEETS = [
 {"id": "p32", "name": "Лист 32", "file": "sheets/p32.webp", "px": [1588, 2246], "wk": 1.0, "stack": [-0.22, 0.13, 0.06], "shd": "sheets/p32_shd.webp", "md": 48, "shw": "sheets/p32_shw.webp"},
 {"id": "act11", "name": "Лист 11", "file": "sheets/act11.webp", "px": [1588, 2246], "wk": 1.0, "stack": [-0.2, 0.11, -0.05], "normal": "sheets/act11_n.webp", "shd": "sheets/act11_shd.webp", "md": 48, "shw": "sheets/act11_shw.webp"},
 {"id": "act11b", "name": "Лист 11", "file": "sheets/act11.webp", "px": [1588, 2246], "wk": 1.0, "normal": "sheets/act11_n.webp", "shd": "sheets/act11_shd.webp", "md": 48, "shw": "sheets/act11_shw.webp", "stack": [-0.185, 0.125, 0.12]},
 {"id": "s51", "name": "Лист 51", "file": "sheets/s51.webp", "px": [1588, 992], "wk": 1.0, "desk": [-0.27, -0.03, 0.05], "stack": [-0.19, 0.07, -0.02], "normal": "sheets/s51_n.webp", "shd": "sheets/s51_shd.webp", "md": 48, "shw": "sheets/s51_shw.webp"},
 {"id": "s42", "name": "Лист 42", "file": "sheets/s42.webp", "px": [802, 1273], "wk": 0.50504, "desk": [0.0, 0.1, -0.1], "stack": [-0.07, 0.14, -0.25], "normal": "sheets/s42_n.webp", "shd": "sheets/s42_shd.webp", "md": 48, "shw": "sheets/s42_shw.webp"}
];
