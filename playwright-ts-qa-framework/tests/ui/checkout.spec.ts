import { test, expect } from '../../fixtures/test';

test('end-to-end checkout totals match item prices', async ({ loggedIn, checkout, page }) => {
  await loggedIn.addToCart('Sauce Labs Backpack');
  await loggedIn.addToCart('Sauce Labs Bike Light');
  await expect(loggedIn.cartBadge).toHaveText('2');
  await loggedIn.openCart();
  const prices = (await page.locator('[data-test="inventory-item-price"]').allTextContents()).map(p => Number(p.replace('$', '')));
  await checkout.start();
  await checkout.fillDetails('Sri', 'Akella', '3000');
  expect(await checkout.itemTotal()).toBeCloseTo(prices.reduce((a, b) => a + b, 0), 2);
  await checkout.finish();
});

test('sorting by price low-high is ascending', async ({ loggedIn }) => {
  await loggedIn.sortBy('lohi');
  const p = await loggedIn.prices();
  expect(p).toEqual([...p].sort((a, b) => a - b));
});

test('checkout requires postcode', async ({ loggedIn, checkout, page }) => {
  await loggedIn.addToCart('Sauce Labs Onesie');
  await loggedIn.openCart();
  await checkout.start();
  await checkout.fillDetails('Sri', 'Akella', '');
  await expect(page.locator('[data-test="error"]')).toContainText('Postal Code is required');
});
