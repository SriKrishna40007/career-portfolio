import { test, expect } from '../../fixtures/test';
import users from '../../data/users.json';

test.describe('login (data-driven)', () => {
  for (const u of users) {
    test(`${u.user || '<empty>'} / ${u.ok ? 'valid' : 'invalid'}`, async ({ login, inventory, page }) => {
      await login.goto();
      await login.login(u.user, u.pass);
      if (u.ok) await inventory.expectLoaded();
      else { await login.expectError(new RegExp(u.error!, 'i')); await expect(page).not.toHaveURL(/inventory/); }
    });
  }
});
