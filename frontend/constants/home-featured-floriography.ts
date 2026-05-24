/**
 * 首页全屏花艺章节策展数据。
 * — `coverPhoto`：**同源**路径，文件放在 `frontend/public/images/home-floriography/`。
 * — `coverHueRotateDeg`：仅当多屏共用一张图时微调色相；每花独立图时可省略。
 * — `coverFallback`：**春意浅色纸感**垫底（与各花气质略作色相区分）；配图加载失败时亦显示。
 */
export type FeaturedFloriographyEntry = {
  slug: string
  commonName: string
  coreHabit: string
  regionTip: string
  floriography: string
  introversion: string
  coverPhoto: string
  coverFallback: string
  coverHueRotateDeg?: number
}

/**
 * 策展顺序与 `images/webp/` 中插画对应（已复制为 ASCII 文件名至 public）：
 * 雪绒花、夕雾、菟葵、黑种草、银扇草
 */
export const FEATURED_FLORIOGRAPHY: FeaturedFloriographyEntry[] = [
  {
    slug: 'leontopodium-alpinum-placeholder',
    commonName: '雪绒花',
    coreHabit: '喜冷凉（15-20℃）、忌炎热、喜散光。',
    regionTip:
      '北方、高原和高山地区。在中国新疆、青海、甘肃、陕西、山西、内蒙古、河北、辽宁、吉林、黑龙江、山东等省份均有广泛分布。在北京、河北怀来等地地栽，可以无保护越冬。',
    floriography: '珍贵的记忆、坚韧、孤勇。',
    introversion:
      '它生长在人迹罕至的高海拔岩缝中，全身披覆绒毛，只为抵御严寒。它的力量是向内的自我保护和适应，代表着不需要被所有人看见，只在最严酷的环境里，骄傲地为自己存在。',
    coverPhoto: '/images/home-floriography/edelweiss.webp',
    coverFallback:
      'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)',
  },
  {
    slug: 'xu-wu-placeholder',
    commonName: '夕雾',
    coreHabit: '喜温暖、阳光充足，不耐寒。',
    regionTip:
      '南方地区及北方盆栽。在中国境内主要分布于四川、云南等地。适合在南方进行地栽；北方地区则建议盆栽，或作为一年生花卉在春季播种，冬季则需移入温室。',
    floriography: '热烈思念、无限的爱、朦胧的美。',
    introversion:
      '名字本身就带着一种沉静的诗意。它由无数细碎小花聚成伞状，远看如雾似幻，不张扬却自有丘壑。这份「热烈」是藏在心底的，是内心世界波澜壮阔，外表却依然沉静内敛。',
    coverPhoto: '/images/home-floriography/gypsophila.webp',
    coverFallback:
      'linear-gradient(165deg, #faf8fc 0%, #f3f5fb 43%, #edf1f9 100%)',
  },
  {
    slug: 'eranthis-placeholder',
    commonName: '菟葵',
    coreHabit: '喜冷凉（10-12℃）、不耐高温。',
    regionTip:
      '东北地区。在中国主要分布于辽宁、吉林等地，多生长于山地林中或林边草地的阴凉处。南方的高温高湿环境对其生长非常不利。',
    floriography: '冷静、沉静、内向。',
    introversion:
      '非常少见的花语直接点明「内向」的切题花卉。它在冬末春初的寒风中开放，低垂着头，花瓣带着半透明的质感，仿佛把所有情绪都包裹在花心深处。那是一种对自我世界的清醒认知和温柔守护。',
    coverPhoto: '/images/home-floriography/eranthis.webp',
    coverFallback:
      'linear-gradient(165deg, #fbfcf6 0%, #f6faeb 46%, #eff5e4 100%)',
  },
  {
    slug: 'nigella-placeholder',
    commonName: '黑种草',
    coreHabit: '喜冷凉气候，忌高温高湿。',
    regionTip:
      '北方和西北地区。在中国，新疆、西藏、云南等地有种植，尤其是在新疆的吐鲁番、哈密等地分布较多。其「喜冷凉」的特性很适合黄河以北的地区种植。',
    floriography: '困惑、无尽的思念、清新的爱。',
    introversion:
      '它的叶子和花朵都笼罩在一层细如云雾的苞叶中，仿佛在谜团中保持自我。有个别名叫「迷雾中的爱人」，这份在纷乱思绪中依然能静静梳理内心的能力，本身就是一种强大的内向生长力。',
    coverPhoto: '/images/home-floriography/nigella.webp',
    coverFallback:
      'linear-gradient(165deg, #f7f8fb 0%, #f2f5fa 44%, #eceff7 100%)',
  },
  {
    slug: 'lunaria-placeholder',
    commonName: '银扇草',
    coreHabit: '耐寒性强，但对高温敏感，怕热怕晒。',
    regionTip:
      '华东沿海及台湾。在中国主要分布于福建、江苏、台湾等省份。南方大部分地区度夏困难，建议在夏季置于凉爽通风处。',
    floriography: '真诚、永不变、银白色的回忆。',
    introversion:
      '它最迷人的不是鲜花，而是花谢后留下的果荚。外皮脱落后，会露出一层极薄、闪耀着珍珠光泽的银白色薄膜，如同一轮满月。它诠释了生命中最核心的美，往往是在褪去一切外在繁华后，从内在空灵、坚韧地展现出来。',
    coverPhoto: '/images/home-floriography/lunaria.webp',
    coverFallback:
      'linear-gradient(165deg, #f8faf9 0%, #f1f7f6 43%, #ecf3f1 100%)',
  },
]
