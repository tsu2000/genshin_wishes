# 🎰 Genshin Impact WishStats

**👉 [Try the web app](https://gi-wish.streamlit.app)**

<img width="1921" height="1080" alt="wish" src="https://github.com/user-attachments/assets/8e1251de-6546-4e3c-b080-610e3838432c" />

**Genshin Impact WishStats** is an interactive Streamlit app that shows how Genshin Impact's wish and pity system works. See your odds at any pity count and simulate what your saved wishes might get you.

## Features

- **🎲 5★ Wish System Overview:** interactive charts of the per-pull rate, cumulative probability and first-5★ distribution for character and weapon banners
- **🕹️ Drop Rate Simulator:** enter your wishes, current 4★ and 5★ pity and banner type to see the likely mix of 3★, 4★ and 5★ drops

## Run locally

Requires Python 3.12 or newer.

```bash
git clone https://github.com/tsu2000/genshin_wishes
cd genshin_wishes
pip install -r requirements.txt
streamlit run 1_*.py
```

On Windows PowerShell, replace the last command with `streamlit run (Get-Item 1_*.py).Name`.

## Disclaimer

This is an unofficial fan project, not affiliated with HoYoverse. All probabilities are estimates based on community models.
