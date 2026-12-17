# UIT-Z1nQ Blog

Blog cá nhân và kho CTF Writeups sử dụng [Hugo](https://gohugo.io/) và theme [hugo-theme-spectra](https://github.com/JoeYang1412/hugo-theme-spectra).

## Preview trên máy

```bash
hugo server -D
```

## Import writeup từ `ctf-writeups`

```bash
python3 scripts/import_writeup.py \
  ../ctf-writeups/<Event>/<Challenge>/Solve \
  --category ctf-writeups \
  --title "Tên bài viết" \
  --date 2026-12-17 \
  --tags web ctf \
  --series "Tên giải CTF"
```
