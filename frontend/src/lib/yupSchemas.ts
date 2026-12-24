// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

// skipcq: JS-C1003
import * as yup from 'yup';
import { get_gap_solutions } from '$lib/parts';

// Die Meldungen sind Schlüssel der Sprachdateien und werden im Editor übersetzt
export const ABCDQuestionSchema = yup
	.array()
	.of(
		yup.object({
			right: yup.boolean().required(),
			answer: yup.string().required('validation.answer')
		})
	)
	.min(2, 'validation.min2')
	.max(16, 'validation.max16');

export const VotingQuestionSchema = yup
	.array()
	.of(
		yup.object({
			answer: yup.string().required('validation.answer'),
			image: yup.string().optional().nullable()
		})
	)
	.min(2, 'validation.min2')
	.max(16, 'validation.max16');

export const RangeQuestionSchema = yup.object({
	min: yup.number(),
	max: yup.number(),
	min_correct: yup.number(),
	max_correct: yup.number()
});

export const TextQuestionSchema = yup
	.array()
	.of(
		yup.object({
			case_sensitive: yup.boolean().required(),
			answer: yup.string().required('validation.answer')
		})
	)
	.min(1, 'validation.min1')
	.max(16, 'validation.max16');

export const MatchQuestionSchema = yup
	.array()
	.of(
		yup.object({
			answer: yup.string().trim().required('validation.pair'),
			match: yup.string().trim().required('validation.pair')
		})
	)
	.min(2, 'validation.min2pairs')
	.max(10, 'validation.max10');

export const GapQuestionSchema = yup.object({
	text: yup
		.string()
		.max(2000, 'validation.gap_long')
		.test('has-gap', 'validation.gap', (v) => get_gap_solutions(v ?? '').length > 0)
		.test('max-gaps', 'validation.gap_many', (v) => get_gap_solutions(v ?? '').length <= 15)
});

export const dataSchema = yup.object({
	public: yup.boolean().required(),
	type: yup.string(),
	title: yup
		.string()
		.required('validation.title_req')
		.min(3, 'validation.title_min')
		.max(300, 'validation.title_max'),
	description: yup
		.string()
		.required('validation.desc_req')
		.min(3, 'validation.desc_min')
		.max(500, 'validation.desc_max'),
	questions: yup
		.array()
		.of(
			yup.object({
				question: yup.string().required('validation.q_req').max(299, 'validation.q_long'),
				time: yup.number().typeError('validation.time').required('validation.time').positive('validation.time'),
				code: yup.string().nullable().max(5000, 'validation.code_long'),
				image: yup.string().nullable().lowercase(),
				answers: yup.lazy((v) => {
					if (Array.isArray(v)) {
						// Noch keine Antwort angelegt
						if (v.length === 0) return yup.array().min(1, 'validation.min1');
						if (typeof v[0].match === 'string') {
							return MatchQuestionSchema;
						} else if (typeof v[0].right === 'boolean') {
							return ABCDQuestionSchema;
						} else if (typeof v[0].case_sensitive === 'boolean') {
							return TextQuestionSchema;
						} else if (v[0].id !== undefined) {
							return VotingQuestionSchema;
						} else if (v[0].answer !== undefined) {
							return VotingQuestionSchema;
						}
					} else if (typeof v === 'string' || v instanceof String) {
						return yup.string().required('validation.slide').nullable();
					} else if (typeof v?.text === 'string') {
						return GapQuestionSchema;
					} else {
						return RangeQuestionSchema;
					}
				})
			})
		)
		.min(1, 'validation.q_min')
		.max(50, 'validation.q_max')
});
