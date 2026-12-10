// sheets.js — листы дела в лёгкой странице (стол, осмотр в руках, доска). Файл пишет tools/lite_sheets.py по tools/lite_sheets.json: руками не править.
// file — картинка листа с прозрачностью по форме бумаги; normal — рельеф (ось y — вниз по картинке); shd, shw — тени по форме листа для стола и доски;
// px — размер картинки; wk — ширина листа в долях целого А4; md — поле тени стола в точках картинки; desk — место на столе: x, z, поворот.
export const SHEETS = [
 {"id": "s51", "name": "Лист 51", "file": "sheets/s51.png", "px": [1588, 992], "wk": 1.0, "desk": [-0.27, -0.03, 0.05], "normal": "sheets/s51_n.png", "shd": "sheets/s51_shd.png", "md": 48, "shw": "sheets/s51_shw.png"},
 {"id": "s42", "name": "Лист 42", "file": "sheets/s42.png", "px": [802, 1273], "wk": 0.50504, "desk": [0.0, 0.1, -0.1], "normal": "sheets/s42_n.png", "shd": "sheets/s42_shd.png", "md": 48, "shw": "sheets/s42_shw.png"}
];
