// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import type { PageLoad } from './$types';

export const load = (async ({ fetch, url }) => {
	const category = url.searchParams.get('category');
	const categories = fetch('/api/v1/quiz/categories').then((r) => (r.ok ? r.json() : { public: [] }));
	const response = await fetch('/api/v1/search/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json'
		},
		body: JSON.stringify({
			q: '*',
			sort: ['created_at:desc'],
			limit: 60,
			category
		})
	});
	return {
		results: await response.json(),
		category,
		categories: (await categories).public as { name: string; count: number }[]
	};
}) satisfies PageLoad;
