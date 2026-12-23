# Playwright + TypeScript QA Framework (UI, mobile web, API, Postman)

Test automation framework built the way QA teams use it in production:

- **Page Object Model** (`pages/`) + **custom fixtures** (`fixtures/test.ts`) with a ready-made logged-in state.
- **Data-driven tests** from JSON (`data/users.json`): valid, locked-out, wrong password, empty fields.
- **End-to-end checkout** that checks the order total equals the sum of item prices.
- **Mobile web** run on an emulated Pixel 7 (same tests, `mobile-chrome` project).
- **API tests** with Playwright's request context: create → read → unauthorised update (403) → token-auth patch → delete → 404.
- **Postman collection** run headless with **Newman** (status, schema-ish and response-time checks).
- Reports: HTML, JUnit XML (for Azure DevOps/Jenkins), traces/screenshots/video on failure.
- **GitHub Actions** pipeline: typecheck → Playwright → Newman → upload report.

Targets are public practice apps: saucedemo.com (UI) and restful-booker.herokuapp.com (API).

## Run
```bash
npm install
npx playwright install chromium
npm test                # 19 tests: 8 UI x 2 devices + 5 API (listed with: npx playwright test --list)
npm run test:api
npm run postman
npm run report          # open the HTML report
```

## Structure
```
pages/        LoginPage, InventoryPage, CheckoutPage (locators + actions)
fixtures/     test.extend with page objects and loggedIn state
data/         test data (JSON)
tests/ui      login (data-driven), checkout, sorting, validation
tests/api     booking lifecycle (serial)
postman/      Newman collection
```

## Verification log
| Check | Result | Date |
|---|---|---|
| `npm run typecheck` | passed | |
| `npx playwright test` | | |
| `npm run postman` | | |
