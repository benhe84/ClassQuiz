// SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
//
// SPDX-License-Identifier: MPL-2.0

// Diese Auszeichnungen lässt auch das Backend zu (ALLOWED_TAGS_FOR_QUIZ), alles andere entfernt es
const TAGS: Record<string, string> = {
	B: 'b',
	STRONG: 'b',
	I: 'i',
	EM: 'i',
	S: 'del',
	STRIKE: 'del',
	DEL: 'del',
	SUB: 'sub',
	SUP: 'sup',
	SMALL: 'small',
	MARK: 'mark'
};
const BLOCKS = ['P', 'DIV', 'BR', 'LI'];

const escape = (s: string) =>
	s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const walk = (node: Node): string => {
	if (node.nodeType === Node.TEXT_NODE) {
		return escape((node.textContent ?? '').replace(/[\u00a0\n\t]/g, ' '));
	}
	if (['SCRIPT', 'STYLE'].includes(node.nodeName)) return '';
	const inner = [...node.childNodes].map(walk).join('');
	const tag = TAGS[node.nodeName];
	if (tag) return inner ? `<${tag}>${inner}</${tag}>` : '';
	return BLOCKS.includes(node.nodeName) ? ` ${inner}` : inner;
};

/** Behält nur einfache Auszeichnungen ohne Attribute, das Ergebnis ist eine Zeile. */
export const clean_html = (html: string): string => {
	const body = new DOMParser().parseFromString(html, 'text/html').body;
	const result = walk(body).replace(/^ +/, '');
	return body.textContent?.trim() ? result : '';
};
