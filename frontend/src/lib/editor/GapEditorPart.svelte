<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { EditorData } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';
	import { get_gap_parts, get_gap_solutions } from '$lib/parts';
	import GapText from '$lib/components/GapText.svelte';

	interface Props {
		selected_question: number;
		data: EditorData;
	}

	let { selected_question, data = $bindable() }: Props = $props();
	const { t } = getLocalization();

	let answers = $derived(data.questions[selected_question].answers);
	let solutions = $derived(get_gap_solutions(answers.text));
	let field: HTMLTextAreaElement;

	// Die falschen Wörter stehen durch Komma getrennt in einem Feld
	let wrong_words = $state((data.questions[selected_question].answers.wrong_words ?? []).join(', '));

	const make_gap = () => {
		const { selectionStart: start, selectionEnd: end, value } = field;
		const marked = value.slice(start, end);
		const word = marked.trim();
		field.focus();
		// Leerzeichen am Rand der Markierung bleiben außerhalb der Lücke
		const before = marked.slice(0, marked.indexOf(word));
		const after = marked.slice(before.length + word.length);
		const text = word || $t('design.gap_example');
		// insertText hält „Rückgängig“ am Leben
		document.execCommand('insertText', false, `${before}[[${text}]]${after}`);
		if (!word) field.setSelectionRange(start + 2, start + 2 + text.length);
	};
</script>

<p class="text-secondary mb-3" id="gap-hint">{$t('design.gap_editor_hint')}</p>
<textarea
	bind:this={field}
	bind:value={answers.text}
	rows="6"
	maxlength="2000"
	class="input h-auto py-3 text-lg leading-relaxed"
	class:gap-code={answers.is_code}
	aria-label={$t('design.gap_text')}
	aria-describedby="gap-hint"
	placeholder={$t('design.gap_placeholder')}
	spellcheck={!answers.is_code}
></textarea>
<button
	type="button"
	class="btn btn-secondary mt-3"
	onmousedown={(e) => e.preventDefault()}
	onclick={make_gap}>{$t('design.make_gap')}</button
>

{#if solutions.length > 0}
	<div class="bg-surface-2 mt-5 rounded-2xl px-5 py-4">
		<p class="label">{$t('design.preview')}</p>
		<GapText parts={get_gap_parts(answers.text)} is_code={answers.is_code} class="text-lg">
			{#snippet gap(i)}<strong class="filled">{solutions[i].join(' / ')}</strong>{/snippet}
		</GapText>
	</div>
{/if}

<fieldset class="mt-6 flex flex-col gap-1">
	<legend class="label">{$t('design.gap_mode')}</legend>
	<label class="flex min-h-11 cursor-pointer items-center gap-3">
		<input type="radio" class="h-5 w-5" value={true} bind:group={answers.word_bank} />
		{$t('design.gap_choose')}
	</label>
	<label class="flex min-h-11 cursor-pointer items-center gap-3">
		<input type="radio" class="h-5 w-5" value={false} bind:group={answers.word_bank} />
		{$t('design.gap_type')}
	</label>
</fieldset>
{#if answers.word_bank}
	<div class="mt-3">
		<label class="label" for="wrong-words">{$t('design.wrong_words')}</label>
		<input
			id="wrong-words"
			type="text"
			class="input"
			maxlength="300"
			bind:value={wrong_words}
			oninput={() =>
				(answers.wrong_words = wrong_words
					.split(',')
					.map((w) => w.trim())
					.filter(Boolean))}
			placeholder={$t('design.wrong_words_example')}
		/>
	</div>
{:else}
	<label class="flex min-h-11 cursor-pointer items-center gap-3">
		<input type="checkbox" class="h-5 w-5" bind:checked={answers.case_sensitive} />
		{$t('design.case')}
	</label>
{/if}
<label class="mt-2 flex min-h-11 cursor-pointer items-center gap-3">
	<input type="checkbox" class="h-5 w-5" bind:checked={answers.is_code} />
	{$t('design.gap_is_code')}
</label>

<style>
	.gap-code {
		font-family: var(--font-code);
	}
	.filled {
		border-bottom: 2px solid var(--link);
		padding: 0 0.3em;
	}
</style>
