// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

import { get_foreground_color } from '$lib/helpers';

/** Standardfarben der Antworten. Beamer, Handy, Editor und Quizansicht nutzen dieselbe Liste. */
export const answer_colors = ['#5B50E0', '#FFB020', '#0F766E', '#FF7A8A'];

/** Zu jeder Farbe gehört eine Form, damit Antworten auch ohne Farbe unterscheidbar sind. */
export const answer_shapes = [
	{ name: 'Kreis', path: 'M12 1a11 11 0 1 0 0 22a11 11 0 1 0 0-22z' },
	{ name: 'Dreieck', path: 'M12 1l12 22H0z' },
	{
		name: 'Quadrat',
		path: 'M3 1h18a2 2 0 0 1 2 2v18a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2z'
	},
	{ name: 'Kreuz', path: 'M8 1h8v7h7v8h-7v7H8v-7H1V8h7z' }
];

export const get_answer_color = (color: string | undefined | null, index: number): string =>
	color ? color : answer_colors[index % answer_colors.length];

/** Hintergrund und lesbare Schriftfarbe als style-Attribut */
export const answer_style = (color: string | undefined | null, index: number): string => {
	const bg = get_answer_color(color, index);
	const fg = get_foreground_color(bg) === 'white' ? '#FFFFFF' : '#14183A';
	return `background-color: ${bg}; color: ${fg};`;
};
