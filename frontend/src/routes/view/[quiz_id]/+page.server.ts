// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import { error } from '@sveltejs/kit';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, parent, request }) => {
	const { quiz_id } = params;
	const res = await fetch(`${process.env.API_URL}/api/v1/quiz/get/public/${quiz_id}`, {
		// Private Quiz gibt das Backend nur an ihre Besitzer heraus
		headers: { cookie: request.headers.get('cookie') ?? '' }
	});
	const { email } = await parent();
	if (res.status === 404 || res.status === 400) {
		error(404);
	} else if (res.status === 200) {
		const quiz = await res.json();
		return {
			quiz,
			logged_in: Boolean(email)
		};
	} else {
		error(500);
	}
};
