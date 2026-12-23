import { test as base } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { InventoryPage } from '../pages/InventoryPage';
import { CheckoutPage } from '../pages/CheckoutPage';

type Pages = { login: LoginPage; inventory: InventoryPage; checkout: CheckoutPage; loggedIn: InventoryPage };

export const test = base.extend<Pages>({
  login: async ({ page }, use) => { await use(new LoginPage(page)); },
  inventory: async ({ page }, use) => { await use(new InventoryPage(page)); },
  checkout: async ({ page }, use) => { await use(new CheckoutPage(page)); },
  // ready-made logged-in state for tests that do not test login itself
  loggedIn: async ({ page }, use) => {
    const l = new LoginPage(page); await l.goto(); await l.login('standard_user', 'secret_sauce');
    const inv = new InventoryPage(page); await inv.expectLoaded(); await use(inv);
  },
});
export { expect } from '@playwright/test';
