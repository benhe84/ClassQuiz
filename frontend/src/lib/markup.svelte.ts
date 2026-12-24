// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

import type katex_type from 'katex';

/**
 * Formeln stehen zwischen Dollarzeichen, Code zwischen Akzenten: $\frac{1}{2}$ und `print(x)`.
 * Preise wie „$5 oder $10“ bleiben Text: Innen darf am Rand kein Leerzeichen stehen
 * und auf das schließende Zeichen keine Ziffer folgen.
 */
const MARKUP = /`([^`<>]+)`|\$(?=[^\s$])([^$<>]*[^$<>\s])\$(?!\d)/g;

// Das Paket ist groß und wird deshalb erst geladen, wenn wirklich eine Formel vorkommt
let lib = $state.raw<typeof katex_type | null>(null);
let loading = false;

export const load_katex = async () => {
	if (loading) return;
	loading = true;
	try {
		const [module] = await Promise.all([import('katex'), import('katex/dist/katex.min.css')]);
		lib = module.default;
	} catch {
		loading = false; // Beim nächsten Text noch einmal versuchen, bis dahin steht der Quelltext da
	}
};

const escape = (text: string) =>
	text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const unescape = (html: string) =>
	html
		.replace(/&lt;/g, '<')
		.replace(/&gt;/g, '>')
		.replace(/&quot;/g, '"')
		.replace(/&nbsp;/g, ' ')
		.replace(/&amp;/g, '&');

export const has_formula = (text: string): boolean =>
	[...(text ?? '').matchAll(MARKUP)].some((m) => m[2] !== undefined);

export const has_markup = (text: string): boolean => (text ?? '').search(MARKUP) !== -1;

/** plain: Der Text ist kein HTML, zum Beispiel eine Antwort */
export const render_markup = (text: string, plain: boolean): string =>
	(plain ? escape(text ?? '') : (text ?? '')).replace(MARKUP, (source, code, formula) => {
		if (code !== undefined) return `<code class="inline-code">${code}</code>`;
		if (!lib) return source;
		return lib.renderToString(unescape(formula), {
			throwOnError: false,
			strict: 'ignore',
			trust: false,
			maxSize: 20,
			maxExpand: 200
		});
	});
