import { Page, Locator, expect } from '@playwright/test';

export class InventoryPage {
  readonly items: Locator; readonly cartBadge: Locator; readonly sort: Locator;
  constructor(private readonly page: Page) {
    this.items = page.locator('[data-test="inventory-item"]');
    this.cartBadge = page.locator('[data-test="shopping-cart-badge"]');
    this.sort = page.locator('[data-test="product-sort-container"]');
  }
  async expectLoaded() { await expect(this.page).toHaveURL(/inventory/); await expect(this.items.first()).toBeVisible(); }
  async addToCart(name: string) {
    await this.items.filter({ hasText: name }).getByRole('button', { name: /add to cart/i }).click();
  }
  async prices(): Promise<number[]> {
    const txt = await this.page.locator('[data-test="inventory-item-price"]').allTextContents();
    return txt.map(t => Number(t.replace('$', '')));
  }
  async sortBy(value: 'lohi' | 'hilo' | 'az' | 'za') { await this.sort.selectOption(value); }
  async openCart() { await this.page.locator('[data-test="shopping-cart-link"]').click(); }
}
