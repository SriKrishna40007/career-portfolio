import { Page, Locator, expect } from '@playwright/test';

export class LoginPage {
  readonly username: Locator; readonly password: Locator; readonly submit: Locator; readonly error: Locator;
  constructor(private readonly page: Page) {
    this.username = page.getByPlaceholder('Username');
    this.password = page.getByPlaceholder('Password');
    this.submit = page.getByRole('button', { name: 'Login' });
    this.error = page.locator('[data-test="error"]');
  }
  async goto() { await this.page.goto('/'); }
  async login(user: string, pass: string) {
    await this.username.fill(user);
    await this.password.fill(pass);
    await this.submit.click();
  }
  async expectError(text: string | RegExp) { await expect(this.error).toContainText(text); }
}
