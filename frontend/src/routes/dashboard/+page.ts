// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

import { redirect } from '@sveltejs/kit';
import type { PageLoad } from './$types';

export const load = (async ({ fetch }) => {
	const quiz_res = await fetch('/api/v1/quiz/overview');
	if (quiz_res.status === 401) redirect(302, '/account/login?returnTo=/dashboard');
	const quizzes = await quiz_res.json();
	const quiztivity_res = await fetch('/api/v1/quiztivity/');
	const quiztivities = await quiztivity_res.json();
	return {
		quizzes,
		quiztivities
	};
}) satisfies PageLoad;
