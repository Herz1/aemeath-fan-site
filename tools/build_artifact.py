"""把站点打包成 claude.ai Artifact 版本（该托管环境禁止外部嵌入：YouTube、Apple 试听、pixiv/X 图片）。

用法：python -I tools/build_artifact.py <输出目录>
- 去掉 <!doctype>/<html>/<head>/<body>（Artifact 会自己包一层）和加载动画
- 注入 window.AMS_NO_EMBED = true：视频改外链、音乐与同人图显示为链接卡片
- 只复制页面用到的资源（官方图只要压缩后的 .webp），并写出 files.txt 供发布时列出
"""
import re
import shutil
import sys
from pathlib import Path

src = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1])
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)

html = (src / 'index.html').read_text(encoding='utf-8')
html = re.sub(r'<!doctype html>\s*', '', html, flags=re.I)
html = re.sub(r'</?html[^>]*>\s*|</?head>\s*|</body>\s*', '', html)
html = re.sub(r'<body[^>]*>', '', html)
html = re.sub(r'<meta charset[^>]*>\s*|<meta name="viewport"[^>]*>\s*|<link rel="icon"[^>]*>\s*', '', html)
html = re.sub(r'<title>.*?</title>\s*', '', html)
html = re.sub(r'<!-- 加载 -->\s*<div id="loader".*?</div>\s*</div>\s*', '', html, flags=re.S)
html = html.replace('<script src="assets/js/i18n.js">', '<script>window.AMS_NO_EMBED = true;</script>\n<script src="assets/js/i18n.js">')
html = '<title>爱弥斯 应援站 · Aemeath</title>\n' + html
assert 'id="loader"' not in html and 'AMS_NO_EMBED' in html
(out / 'index.html').write_text(html, encoding='utf-8')

SUBS = ['assets/css', 'assets/js', 'assets/img/official', 'assets/img/yt', 'assets/img/covers', 'assets/img/chibi',
        'assets/img/fanart', 'assets/audio/zh', 'assets/audio/ja', 'assets/audio/en']
files = []
for sub in SUBS:
    exts = {'.webp'} if sub == 'assets/img/official' else {'.ogg'} if sub.startswith('assets/audio') \
        else {'.css', '.js', '.webp', '.png', '.jpg', '.jpeg', '.gif', '.svg'}
    for f in sorted((src / sub).glob('*')):
        if f.is_file() and f.suffix.lower() in exts:
            dst = out / sub / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            files.append(f'{sub}/{f.name}')
(out / 'files.txt').write_text('\n'.join(files), encoding='utf-8')
print(len(files), 'files,', sum((out / f).stat().st_size for f in files) // 1024, 'KB')
