const {test, expect} = require('@playwright/test');

const number = value => Math.round(Number(value)).toLocaleString('en-US');
const money = value => Number(value).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const percent = (a, b) => b ? `${(a / b * 100).toFixed(1)}%` : '—';
const sum = (rows, field) => rows.reduce((n, row) => n + Number(row[field] || 0), 0);
const metric = (page, label) => page.locator('.metric-card').filter({has: page.locator('.metric-label', {hasText: label})}).locator('.metric-value');
const priority = (page, label) => page.locator('.priority-card').filter({has: page.locator('.priority-owner', {hasText: label})});
const go = (page, name) => page.locator(`.side-nav [data-page="${name}"]`).click();

test('all departments render and reconcile for each available year', async ({page}) => {
  const failures = [];
  page.on('pageerror', error => failures.push(error.message));
  page.on('request', request => { if (!request.url().startsWith('http://127.0.0.1:18765/')) failures.push(`Unexpected request: ${request.url()}`); });
  await page.goto('/');
  await expect(page.locator('#content canvas').first()).toBeVisible();
  const snapshot = await page.evaluate(() => window.PRODUCTPULSE_DATA);
  expect(snapshot.metadata.consistency).toBe('bigquery_time_travel');
  const data = snapshot.data;
  const years = [...new Set(data.fulfillment.map(row => String(row.order_month).slice(0, 4)))];
  expect(years).toContain('2025');
  for (const year of years) {
    await go(page, 'overview');
    await page.locator('#year-select').selectOption(year);
    const sales = data.sales.filter(row => String(row.order_month).startsWith(year));
    const orders = data.fulfillment.filter(row => String(row.order_month).startsWith(year));
    const salesValue = sum(sales, 'completed_item_sales_value');
    const completedItems = sum(sales, 'completed_item_count');
    const returnedItems = sum(sales, 'returned_item_count');
    const completedOrders = sum(orders, 'completed_orders');
    const openOrders = sum(orders, 'recorded_open_status_orders');
    await expect(metric(page, 'Completed sales value')).toHaveText(money(salesValue));
    await expect(metric(page, 'Completed orders')).toHaveText(number(completedOrders));
    await expect(metric(page, 'Return share')).toHaveText(percent(returnedItems, returnedItems + completedItems));
    await expect(priority(page, 'Operations')).toContainText(number(openOrders));
    await expect(priority(page, 'Inventory & supply')).toContainText(number(data.inventory_evidence_summary[0].aged_180_units));
    await expect(priority(page, 'Data & analytics')).toContainText(number(data.quality_evidence_items[0].item_before_order));
    await go(page, 'sales');
    await expect(metric(page, 'Completed sales value')).toHaveText(money(salesValue));
    await expect(metric(page, 'Completed items')).toHaveText(number(completedItems));
    await expect(page.locator('#content canvas').first()).toBeVisible();
    await go(page, 'returns');
    await expect(metric(page, 'Returned items')).toHaveText(number(returnedItems));
    await expect(metric(page, 'Return share')).toHaveText(percent(returnedItems, returnedItems + completedItems));
    await go(page, 'operations');
    await expect(metric(page, 'Completed orders')).toHaveText(number(completedOrders));
    await expect(metric(page, 'Recorded open status')).toHaveText(number(openOrders));
    await go(page, 'customers');
    const customers = data.customers.filter(row => String(row.registration_year) === year);
    await expect(metric(page, 'Registered customers')).toHaveText(number(sum(customers, 'registered_customers')));
    await go(page, 'marketing');
    const path = data.marketing_session_summary.find(row => String(row.event_year) === year);
    await expect(metric(page, 'Product sessions')).toHaveText(number(path?.product_sessions || 0));
    await go(page, 'inventory');
    await expect(metric(page, 'Aged 180+ days')).toHaveText(number(data.inventory_evidence_summary[0].aged_180_units));
    await expect(page.locator('#year-select')).toBeDisabled();
    await go(page, 'quality');
    await expect(page.locator('#content')).toContainText(number(data.quality_evidence_items[0].item_before_order));
    await expect(page.locator('#year-select')).toBeDisabled();
  }
  expect(failures).toEqual([]);
});

test('navigation works at a narrow screen width', async ({page}) => {
  await page.setViewportSize({width: 390, height: 844});
  await page.goto('/');
  await page.getByRole('button', {name: 'Toggle navigation'}).click();
  await go(page, 'operations');
  await expect(page.locator('#page-title')).toHaveText('A closer look at fulfillment.');
  await expect(page.getByRole('button', {name: 'Toggle navigation'})).toHaveAttribute('aria-expanded', 'false');
});
