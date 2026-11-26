# Yera Journey — Robot ya Kutafuta Leads za Utalii Tanzania

Bot hii inafanya kazi **kila siku (saa 24, bila wewe kuwepo)** na kukuletea **leads 5 mpya** za:

1. **Watalii (Mtalii)** — watu wanaopanga kuja Tanzania (Serengeti, Kilimanjaro, Zanzibar, layover ya masaa 24 Dar/JRO n.k.) na wanauliza "which tour operator?", "itinerary advice", "budget"...
2. **Mawakala (Wakala)** — travel agencies / DMC za nje zinazotafuta *ground handler*, *meet & greet / ushering* ya uwanja wa ndege, au mshirika wa B2B Tanzania.

Kwa kila lead unapata: kichwa, link, tarehe, chanzo, alama (score) na **rasimu ya ujumbe** wa kumtumia.
Wewe ndiye unatuma ujumbe mwenyewe — bot haitumi spam kwa watu.

## Inavyofanya kazi
- Inatafuta **Reddit** (r/travel, r/Africa, r/tanzania, r/safari, r/travelagents...) na **web** (DuckDuckGo bure, au Brave Search API ukiweka key).
- Inapima kila matokeo: lazima itaje sehemu ya Tanzania, iwe na nia ya kununua ("looking for", "recommend", "quote", "DMC"...), iwe mpya (≤ siku 14), na isiwe tangazo la kampuni nyingine.
- Inachagua 5 bora (inajaribu kuweka hadi mawakala 2 + watalii), haitarudia lead uliyopewa jana (`data/seen.json`).
- Inahifadhi `leads/YYYY-MM-DD.md` na `leads/all_leads.csv` (fungua kwa Excel/Google Sheets; safu ya `status` ni yako kufuatilia).
- Inatuma ripoti kwa **Email** na/au **Telegram** ukiweka secrets.

## Kuanzisha (dakika 5)
1. Push repo hii GitHub. Workflow `.github/workflows/daily-leads.yml` itaendesha kila siku 07:00 (saa za Tanzania).
2. GitHub → **Settings → Secrets and variables → Actions → New repository secret** — weka unazotaka:

| Secret | Maana |
|---|---|
| `SMTP_USER` | Gmail yako (mf. `jina@gmail.com`) |
| `SMTP_PASSWORD` | Gmail **App Password** (Google Account → Security → App passwords) |
| `LEADS_EMAIL_TO` | Email ya kupokea leads |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` | Hiari: pokea leads Telegram (tengeneza bot kwa @BotFather) |
| `BRAVE_API_KEY` | Hiari: matokeo bora ya web (brave.com/search/api — kuna mpango wa bure) |

3. **Actions → Leads za kila siku → Run workflow** kujaribu mara ya kwanza.

## Kuendesha kwenye kompyuta yako
```bash
pip install -r requirements.txt
python -m leadbot.main --dry-run   # onyesha tu
python -m leadbot.main -n 5        # hifadhi + tuma
python -m pytest -q tests          # tests
```

## Kubadilisha
Kila kitu kiko `leadbot/config.py`: idadi ya leads, maneno ya kutafuta, subreddits, maneno ya alama.
Ujumbe wa kutuma uko `leadbot/outreach.py` — weka jina la kampuni, simu/WhatsApp, website yako.
