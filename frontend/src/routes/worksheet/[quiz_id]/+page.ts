// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

import type { PageLoad } from './$types';
import type { QuizData } from '$lib/quiz_types';

export const load: PageLoad = async ({ params, fetch }) => {
	const res = await fetch(`/api/v1/quiz/get/${params.quiz_id}`);
	return { quiz: res.ok ? ((await res.json()) as QuizData & { id: string }) : null };
};
