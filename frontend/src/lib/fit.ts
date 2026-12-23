// SPDX-FileCopyrightText: 2026 benhe84
//
// SPDX-License-Identifier: MPL-2.0

/**
 * Verkleinert den Inhalt, bis er ohne Scrollen in den Bereich passt (z. B. sehr lange Fragen am Beamer).
 * Die Größen im Inhalt müssen dafür mit `var(--fit)` multipliziert werden.
 */
export const fit = (node: HTMLElement) => {
	const apply = () => {
		for (let scale = 1; scale >= 0.4; scale -= 0.04) {
			node.style.setProperty('--fit', scale.toFixed(2));
			if (node.scrollHeight <= node.clientHeight + 1) break;
		}
	};
	const resize = new ResizeObserver(apply);
	const mutation = new MutationObserver(apply);
	resize.observe(node);
	mutation.observe(node, { childList: true, characterData: true, subtree: true });
	node.addEventListener('load', apply, true);
	document.fonts?.ready.then(apply);
	apply();

	return {
		destroy() {
			resize.disconnect();
			mutation.disconnect();
			node.removeEventListener('load', apply, true);
		}
	};
};
