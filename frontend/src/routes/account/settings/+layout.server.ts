// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import { redirect } from '@sveltejs/kit';

export async function load({ parent, url }) {
	const { email } = await parent();
	if (!email) {
		redirect(302, `/account/login?returnTo=${url.pathname}`);
	}
	return {
		email
	};
}
