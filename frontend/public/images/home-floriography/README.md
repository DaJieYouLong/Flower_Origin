当前首页五章使用的文件（由 `images/webp/` 同步为 **ASCII 文件名**，避免 URL/工具乱码）：

| 花卉   | public 内文件名        |
|--------|------------------------|
| 雪绒花 | `edelweiss.webp`      |
| 夕雾   | `gypsophila.webp`    |
| 菟葵   | `eranthis.webp`      |
| 黑种草 | `nigella.webp`       |
| 银扇草 | `lunaria.webp`       |

源目录里若还有 **`花卉1.webp`** 等未纳入上表的文件，需自行决定对应哪一章，或替换掉其中一张后改 `frontend/constants/home-featured-floriography.ts` 里的 `coverPhoto`。

更新插图时：可直接覆盖上述同名 webp，或改常量中的路径。
