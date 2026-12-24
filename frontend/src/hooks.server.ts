// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import type { Handle } from '@sveltejs/kit';
import * as jose from 'jose';

/** @type {import('@sveltejs/kit').Handle} */
export const handle: Handle = async ({ event, resolve }) => {
	const access_token = event.cookies.get('access_token');
	if (!access_token) {
		event.locals.email = null;
		return resolve(event);
	}
	const jwt = jose.decodeJwt(access_token.replace('Bearer ', ''));
	if (!jwt) {
		event.locals.email = null;
		return resolve(event);
	}
	// The login page redirects everyone who is signed in, so it must not trust a token
	// whose account was locked or signed out in the meantime
	const is_login = event.url.pathname === '/account/login';
	// if token expires, do a request to get a new one and set the response-cookies on the response
	if (Date.now() >= jwt.exp * 1000 || is_login) {
		const res = await fetch(`${process.env.API_URL}/api/v1/users/check`, {
			method: 'GET',
			headers: {
				'Content-Type': 'application/json',
				Cookie: event.request.headers.get('cookie') || ''
			}
		});
		if (res.ok) {
			event.locals.email = await res.text();
			const resp = await resolve(event);
			const new_cookie = res.headers.get('set-cookie');
			try {
				if (new_cookie) resp.headers.set('Set-Cookie', new_cookie);
			} catch {
				/* empty */
			}
			return resp;
		}
		if (res.status === 401) {
			event.cookies.delete('access_token', { path: '/', secure: false });
			event.locals.email = null;
			return resolve(event);
		}
	}
	event.locals.email = jwt.sub;
	return resolve(event);
};
