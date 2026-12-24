// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

import type { GapQuizAnswer, MatchQuizAnswer } from '$lib/quiz_types';

// Muss zu GAP_REGEX im Backend passen (classquiz/db/models.py)
const GAP = /\[\[([^[\]]+)\]\]/;

export const get_gap_parts = (text: string): string[] =>
	(text ?? '').split(GAP).filter((_, i) => i % 2 === 0);

/** Alle richtigen Antworten je Lücke, die erste ist die Musterlösung */
export const get_gap_solutions = (text: string): string[][] =>
	(text ?? '')
		.split(GAP)
		.filter((_, i) => i % 2 === 1)
		.map((gap) => {
			const words = gap
				.split('|')
				.map((word) => word.trim())
				.filter(Boolean);
			return words.length ? words : [gap];
		});

export const shuffle = <T>(list: T[]): T[] => {
	const copy = [...list];
	for (let i = copy.length - 1; i > 0; i--) {
		const j = Math.floor(Math.random() * (i + 1));
		[copy[i], copy[j]] = [copy[j], copy[i]];
	}
	return copy;
};

export const get_gap_words = (answers: GapQuizAnswer): string[] | null =>
	answers.word_bank
		? [...get_gap_solutions(answers.text).map((s) => s[0]), ...(answers.wrong_words ?? [])]
		: null;

const normalize = (text: string) => text.split(/\s+/).filter(Boolean).join(' ');

/** Welche Lücken richtig sind, für das Üben ohne Server */
export const rate_gaps = (answers: GapQuizAnswer, given: string[]): boolean[] =>
	get_gap_solutions(answers.text).map((solutions, i) => {
		const word = normalize(given[i] ?? '');
		return solutions.some((s) =>
			answers.case_sensitive
				? normalize(s) === word
				: normalize(s).toLowerCase() === word.toLowerCase()
		);
	});

export const rate_pairs = (answers: MatchQuizAnswer[], given: string[]): boolean[] =>
	answers.map((pair, i) => pair.match.trim() === (given[i] ?? '').trim());
