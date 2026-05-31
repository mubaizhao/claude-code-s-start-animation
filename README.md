# Claude Code 个性启动动画

每次启动 Claude Code 时播放的全屏水墨山水动画，约 14 秒。

A fullscreen ink-wash-painting splash animation that plays every time Claude Code launches (~14s).

## 效果 / Features

- **水墨画背景轮换** — `painting/` 目录下 7 张高清水墨山水画，每次启动自动换一张，七次一循环
- **Clawd 像素螃蟹** — 从画面中央缩小走入、放大落位到上方，带弹跳步伐
- **逐字淡入文字** — 三行文字每个字依次从透明渐现为墨色，配合 ease-out 缓动
- **火花粒子** — Clawd 周围飘散的暖色光点
- **交互** — 点击 Clawd 触发弹性摇晃，点击其他区域或按 Esc 提前关闭

## 动画时间轴

```
0s        1s        5.5s      6s        9.8s      13.2s     14.2s
│ 黑屏淡入 │ Clawd走入+背景展开 │ 安定 │ 逐字淡入三行文字 │ 静持 │ 淡出 │
```

## 运行 / Usage

```bash
python welcome.py
```

### 依赖

```
pip install Pillow
```

需要系统安装 **Microsoft YaHei** 字体（Windows 自带）。

### 接入 Claude Code

在 PowerShell profile 中添加一个包装函数，启动 Claude Code 前先后台运行动画：

```powershell
function claude {
    Start-Process pythonw "D:\Test_Claude\welcome.py"
    & "C:\Users\<你的用户名>\.local\bin\claude.exe" @args
}
```

## 自定义 / Customization

| 项目 | 方法 |
|------|------|
| 更换背景画 | 替换 `painting/` 下的 `1.jpg` ~ `7.jpg`，分辨率 ≥1920×1080 |
| 增减画作数量 | 修改 `welcome.py` 中 `PAINTING_COUNT` 常量 |
| 修改文字 | 修改 `__init__` 中 `_text1_full` / `_text2_full` / `_text3_full` |
| 调整时长 | 修改类常量 `WALK_END`、`TEXT1_START` 等（单位：毫秒） |
| 修改 Clawd 造型 | 编辑 `CLAWD_GRID` 像素网格，参考 `claude_code_xingxiang.png` |

## 项目结构

```
├── welcome.py                 # 动画主程序
├── painting/                  # 水墨画背景（7张，轮换）
│   ├── 1.jpg ~ 7.jpg
│   └── .counter               # 轮换计数器（gitignored）
├── claude_code_xingxiang.png  # Clawd 像素造型参考图
└── README.md
```

## License

MIT
