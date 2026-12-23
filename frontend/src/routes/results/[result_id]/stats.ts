// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

import { QuizQuestionType, type Question } from '$lib/quiz_types';

export interface QuestionStat {
	/** Abstimmungen und Folien haben keine richtige Antwort */
	rated: boolean;
	right: number;
	total: number;
	percent: number | null;
}

export const get_question_stats = (
	questions: Question[],
	answers: { right: boolean }[][]
): QuestionStat[] =>
	questions.map((question, i) => {
		const rated =
			question.type !== QuizQuestionType.VOTING && question.type !== QuizQuestionType.SLIDE;
		const total = answers[i]?.length ?? 0;
		const right = rated ? (answers[i] ?? []).filter((a) => a.right).length : 0;
		return { rated, right, total, percent: rated && total ? Math.round((right / total) * 100) : null };
	});

/** Index der Frage mit dem kleinsten Anteil richtiger Antworten, null wenn alles richtig war */
export const get_hardest = (stats: QuestionStat[]): number | null => {
	let hardest: number | null = null;
	stats.forEach((stat, i) => {
		if (stat.percent === null || stat.right === stat.total) return;
		if (hardest === null || stat.right / stat.total < stats[hardest].right / stats[hardest].total)
			hardest = i;
	});
	return hardest;
};
