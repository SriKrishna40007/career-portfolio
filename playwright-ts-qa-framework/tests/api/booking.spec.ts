import { test, expect, APIRequestContext } from '@playwright/test';

const booking = {
  firstname: 'Sri', lastname: 'Akella', totalprice: 420, depositpaid: true,
  bookingdates: { checkin: '2027-01-10', checkout: '2027-01-14' }, additionalneeds: 'Breakfast',
};

async function token(request: APIRequestContext): Promise<string> {
  const r = await request.post('/auth', { data: { username: 'admin', password: 'password123' } });
  expect(r.ok()).toBeTruthy();
  return (await r.json()).token;
}

test.describe.serial('booking API lifecycle', () => {
  let id: number;

  test('create returns the same payload and an id', async ({ request }) => {
    const r = await request.post('/booking', { data: booking });
    expect(r.status()).toBe(200);
    const body = await r.json();
    expect(body.bookingid).toEqual(expect.any(Number));
    expect(body.booking).toMatchObject(booking);
    id = body.bookingid;
  });

  test('read matches what was created', async ({ request }) => {
    const r = await request.get(`/booking/${id}`);
    expect(await r.json()).toMatchObject(booking);
  });

  test('update without token is rejected (403)', async ({ request }) => {
    const r = await request.put(`/booking/${id}`, { data: { ...booking, totalprice: 1 } });
    expect(r.status()).toBe(403);
  });

  test('partial update with token', async ({ request }) => {
    const r = await request.patch(`/booking/${id}`, { data: { totalprice: 500 }, headers: { Cookie: `token=${await token(request)}` } });
    expect(r.status()).toBe(200);
    expect((await r.json()).totalprice).toBe(500);
  });

  test('delete then 404', async ({ request }) => {
    const del = await request.delete(`/booking/${id}`, { headers: { Cookie: `token=${await token(request)}` } });
    expect(del.status()).toBe(201);
    expect((await request.get(`/booking/${id}`)).status()).toBe(404);
  });
});
