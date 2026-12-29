# Run panna steps (Windows)

## Muthal thadavai mattum
1. Zip-ai **puthu folder**-il extract pannunga (Python 3.12 or mela venum).
2. `setup.bat` double-click pannunga. "SETUP FINISHED" varum varai wait pannunga.

## Eppovum
3. `run.bat` double-click pannunga. Antha window-ai close panna koodathu.
4. Browser: http://127.0.0.1:8000/

## Email set panna (Gmail)
1. Google Account -> Security -> 2-Step Verification ON pannunga.
2. "App passwords" thedi oru puthu password create pannunga (16 letters).
3. `.env.example` file-ai copy panni peyarai `.env` endru maathunga. Ungal Gmail + app password type pannunga.
4. `run.bat` close panni marubadi open pannunga.
5. Test email: `venv\Scripts\activate` then `python manage.py sendtestemail yourmail@gmail.com`

`.env` illaiyenil email anuppaathu; run.bat window-il mattum print aagum.
`.env` file-ai GitHub-il podavo, yaarukkum anuppavo koodathu.

## Flow
1. Student: Register -> form fill -> email-il test link varum
2. Student: link click -> login -> "Waiting for admin permission"
3. Admin: login -> **Start Requests** -> **Allow**
4. Student page thaanaaga test-ku pogum -> camera allow -> test -> Submit -> marks

## Logins (local demo)
| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@12345 |
| Trainer | trainer1 | Trainer@12345 |
| Student | student1 | Student@12345 |

## Mukkiyam
`127.0.0.1` link **intha computer-il mattum** velai seyyum. Veru phone / computer students-ku site online (Vercel) irukkanum;
appothu `SITE_URL=https://your-site.vercel.app` set pannunga. `setup.bat` live database-il run panna koodathu.
