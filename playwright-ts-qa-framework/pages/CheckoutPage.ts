import { Page, expect } from '@playwright/test';

export class CheckoutPage {
  constructor(private readonly page: Page) {}
  async start() { await this.page.locator('[data-test="checkout"]').click(); }
  async fillDetails(first: string, last: string, postcode: string) {
    await this.page.locator('[data-test="firstName"]').fill(first);
    await this.page.locator('[data-test="lastName"]').fill(last);
    await this.page.locator('[data-test="postalCode"]').fill(postcode);
    await this.page.locator('[data-test="continue"]').click();
  }
  async itemTotal(): Promise<number> {
    const t = await this.page.locator('[data-test="subtotal-label"]').textContent();
    return Number((t ?? '').replace(/[^0-9.]/g, ''));
  }
  async finish() {
    await this.page.locator('[data-test="finish"]').click();
    await expect(this.page.locator('[data-test="complete-header"]')).toHaveText(/thank you/i);
  }
}
