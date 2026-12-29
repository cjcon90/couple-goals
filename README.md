# Year plan

A small web app for two people planning a year together. You both answer the same questions without seeing each other's answers, then swap, say what you're in for, make each other a few promises, and end up with one plan.

One copy is for one couple. There's no email and no sign-up: the first person sets it up and sends the other an invite code.

## Run it

You need Docker.

```bash
cp compose.example.yml compose.yml    # then change SECRET_KEY and SITE_URL
mkdir data && sudo chown 1000:1000 data
docker compose up -d --build
```

Open the site and sign up. The first person to do that starts the plan and gets an invite code for the other person. After that, nobody gets in without the code, so sign up as soon as it's running.

To use it away from home, put it behind something that does HTTPS, and set `SITE_URL` to the `https://` address.

## Good to know

- **The questions** are in `app/questions.toml`. Change them before anyone starts answering.
- **Forgotten password:** `docker compose exec site flask --app run reset-link NAME` prints a link that works once, for a day.
- **Everything is in `data/plan.db`.** Back up that file. If it goes missing the app won't start, rather than quietly beginning an empty plan.
- **Hidden answers** are hidden by the server until you've both finished. Whoever runs the server could still open the database, so say so.
- **Next year:** stop the site, move everything in `data` somewhere safe, and start it again.

## Work on it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest        # the browser tests need Chromium, and are skipped without it
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

The rules are in `app/plan.py`. The screens are in `app/static/js/screens/`, written with Preact, which is saved in `app/static/vendor/`. There's nothing to build.
