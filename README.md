# modulo dev board 利用ガイド

nRF5340 を載せた自作キーボード用の Bluetooth 開発ボード「modulo dev board」の利用ガイドです。

**[ガイドを読む](https://biacco42.github.io/modulo-dev-board-guide/)**

- 販売ページ: [BOOTH](https://biacco42.booth.pm/items/9563781)
- パッドの寸法図: [外形とパッド](img/dimensions.svg)、[推奨ランド](img/land-pattern.svg)、[銅箔を避ける場所](img/keepout.svg)、[詳細](img/pad-detail.svg)
- 全パッドの座標: [data/pads.csv](data/pads.csv)
- ZMK で使うためのモジュール: [zmk-component-modulo](https://github.com/Biacco42/zmk-component-modulo)

## 図の作り直し

寸法図は `data/pads.csv` から作っています。

```sh
python3 tools/make_drawings.py
```
