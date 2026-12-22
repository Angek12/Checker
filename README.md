# Scam SMS Checker

Paste a suspicious SMS in English or Kinyarwanda. The app gives a risk score, highlights the warning signs and says what to do next.

![A Kinyarwanda message marked as high risk](docs/screenshot.png)

**Status:** prototype. It can miss scams and can flag safe messages.

## How it works

```mermaid
flowchart LR
    A[React page] -->|message| B[Django REST API]
    B --> C[Rules: known warning signs]
    B --> D[Model: scam-like wording]
    C --> E[Risk score, reasons and advice]
    D --> E
    E --> A
    B -->|result only, never the message| F[(Database)]
```

- **Rules** find known tricks, such as a request for a PIN, a "money sent by mistake" story or a `*21*` code, and explain them.
- **The model** (TF-IDF + logistic regression) compares the wording with 2,560 known scam and safe messages.
- **Reassuring signs**, such as a normal payment notice, lower the risk when there is no warning sign.
- The model alone can say "Be careful". "High risk" always needs a visible warning sign.

## Run it on Windows

You need Python 3.12 or newer and Node.js 22.

```powershell
cd frontend
npm install
npm run build

cd ..\backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
$env:DEBUG="true"
python manage.py migrate
python manage.py train_model
python manage.py runserver
```

Open http://127.0.0.1:8000. The API docs are at http://127.0.0.1:8000/api/docs/.

On Mac or Linux, use `python3 -m venv .venv`, `source .venv/bin/activate` and `export DEBUG=true`.

Run the tests with `pytest`, from the `backend` folder.

## API

| Method | Address | Use |
|---|---|---|
| POST | `/api/v1/checks/` | Check a message: `{"message": "..."}` |
| POST | `/api/v1/checks/{id}/feedback/` | Send `{"feedback": "correct"}` or `"wrong"` |
| GET | `/api/v1/health/` | See if the service is running |

## Results

`python manage.py evaluate_model` writes the full results to `docs/evaluation.json`. "Flagged" means "Be careful" or "High risk".

| Test messages | Scams caught | Safe messages wrongly flagged |
|---|---|---|
| Real English SMS | 274 of 300 | 21 of 296 |
| Written Rwandan messages (English and Kinyarwanda) | 17 of 20 | 0 of 20 |
| Written messages with unusual wording | 10 of 14 | 2 of 14 |
| Real MTN MoMo notices from Rwanda | none in this set | 1 of 1,691 |

**Limits**

- The real scam messages are in English and mostly from other countries.
- All Kinyarwanda messages were written for this project, not collected. The same author wrote the rules and the tests, so those results are likely too good.
- The unusual-wording set influenced an earlier version of the scoring. A false alarm found in the MoMo notices was fixed before the final count.
- Many MoMo notices share the same few formats, so 1,691 notices are not 1,691 different tests.

## Data

| File | Use | Source |
|---|---|---|
| `data/messages.csv` | Training | 260 written messages in English and Kinyarwanda |
| `data/open_english_train.csv` | Training | 2,300 messages from the Scam Shield dataset |
| `data/open_english_test.csv` | Testing only | 596 real messages from the Scam Shield dataset |
| `data/rwanda_test.csv`, `data/challenge.csv` | Testing only | Written messages |

The written messages follow tricks described in [a warning from the Rwanda Investigation Bureau](https://www.rib.gov.rw/updates/news/news-detail/ubutumwa-bwa-rib-buburira-abaturarwanda-hagamijwe-kwirinda-ubujura-bukorerwa-kuri-telefoni-zigendanwa) and [a report by Top Africa News](https://www.topafricanews.com/2026/10/20/mobile-money-scams-persist-as-rwandas-digital-payments-surge/).

**Credits:** the open messages were selected and shortened from [Scam Shield](https://github.com/Mohamedrasheq/scam-shield) (CC BY 4.0). It combines the [IMC 2025 smishing reports](https://github.com/reportsmishing/Smishing-Dataset-IMC25) (CC BY 4.0), the [Mishra and Soni SMS phishing dataset](https://data.mendeley.com/datasets/f45bkkt8pr/1) (CC BY 4.0), the NCSU SMS phishing dataset (MIT) and messages written for Scam Shield.

The MoMo notices came from [a public student project](https://github.com/Ajang-Akoi-Arok/Sample2) with no stated licence. They were used only to measure false alarms and are not included here. To repeat that test, run `python manage.py evaluate_model --momo-xml path\to\file.xml`.

To add a real message to `messages.csv`, remove names, phone numbers and codes, get permission, and set `source` to `collected` and `reviewed` to `yes`. The evaluation then tests on your collected messages separately.

## Privacy

Messages are analysed in memory and are not saved. The database keeps only the score, level, warning-sign names, feedback and time.
