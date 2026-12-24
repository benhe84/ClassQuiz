<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { run } from 'svelte/legacy';
	import type { Answers, EditorData } from '$lib/quiz_types';
	import { has_markup } from '$lib/markup.svelte';
	import RichText from '$lib/components/RichText.svelte';
	import FormulaTools from '$lib/editor/FormulaTools.svelte';
	import CodeEditor from '$lib/editor/CodeEditor.svelte';
	import { QuizQuestionType } from '$lib/quiz_types';
	import RangeEditor from '$lib/editor/RangeSelectorEditorPart.svelte';
	import { reach } from 'yup';
	import { dataSchema } from '$lib/yupSchemas';
	import Spinner from '../Spinner.svelte';
	import InlineEditor from '$lib/inline-editor.svelte';
	import { getLocalization } from '$lib/i18n';
	import MediaComponent from '$lib/editor/MediaComponent.svelte';

	const { t } = getLocalization();

	interface Props {
		data: EditorData;
		selected_question: number;
		edit_id: string;
	}
	let { data = $bindable(), selected_question = $bindable(), edit_id = $bindable() }: Props = $props();

	let uppyOpen = $state(false);
	let unique = $state({});

	const correctTimeInput = (_) => {
		let time = data.questions[selected_question].time;
		if (time === null || time === undefined) { data.questions[selected_question].time = ''; time = ''; }
		if (data.questions[selected_question].time > 3) {
			data.questions[selected_question].time = data.questions[selected_question].time.toString().slice(0, 3);
		}
	};
	const set_unique = () => { unique = {}; };
	run(() => { correctTimeInput(data.questions[selected_question].time); });
	run(() => { selected_question; set_unique(); });

	let image_url = $state('');
	const update_image_url = () => { image_url = data.questions[selected_question].image; };
	run(() => { update_image_url(); selected_question; data.questions; });

	const type_to_name = {
		RANGE: $t('words.range'),
		ABCD: $t('words.multiple_choice'),
		VOTING: $t('words.voting'),
		TEXT: $t('words.text'),
		ORDER: $t('words.order'),
		CHECK: $t('words.check_choice'),
		MATCH: $t('design.match'),
		GAP: $t('design.gap_text')
	};

	// Formeln und Code zeigt der Editor als Vorschau, denn die Felder enthalten den Quelltext
	const get_previews = (answers: Answers): string[] =>
		(Array.isArray(answers) ? answers.flatMap((a) => [a.answer, a.match]) : []).filter(has_markup);
	let last_field: HTMLElement | undefined = $state();

	const duplicate = () => {
		const copy = JSON.parse(JSON.stringify(data.questions[selected_question]));
		data.questions.splice(selected_question + 1, 0, copy);
		data.questions = data.questions;
		selected_question += 1;
	};
	const remove = () => {
		if (!confirm($t('design.confirm_q'))) return;
		const index = selected_question;
		selected_question = -1;
		data.questions.splice(index, 1);
		data.questions = data.questions;
	};
</script>

{#if data.questions[selected_question].type === QuizQuestionType.SLIDE}
	<div class="card overflow-hidden p-0">
		{#await import('./slide.svelte')}
			<Spinner />
		{:then c}
			<c.default bind:data={data.questions[selected_question]} />
		{/await}
	</div>
	<div class="mt-4 flex flex-wrap gap-x-6">
		<button type="button" class="link min-h-11" onclick={duplicate}>{$t('design.duplicate')}</button>
		<button type="button" class="link text-danger min-h-11" onclick={remove}>{$t('design.delete_q')}</button>
	</div>
{:else}
	{@const type = data.questions[selected_question].type}
	<div class="grid items-start gap-6 xl:grid-cols-[1fr_16rem]">
		<div
			class="card flex min-w-0 flex-col gap-7 sm:p-7"
			onfocusin={(e) => {
				const field = e.target as HTMLElement;
				if (field.matches('input[type="text"], textarea:not(#q_code), .rich-text')) last_field = field;
			}}
		>
			<div>
				<span class="label">{$t('words.question')} {selected_question + 1}</span>
				{#key unique}
					<InlineEditor
						large
						label="{$t('words.question')} {selected_question + 1}"
						invalid={!reach(dataSchema, 'questions[].question').isValidSync(
							data.questions[selected_question].question
						)}
						bind:text={data.questions[selected_question].question}
					/>
					{#if has_markup(data.questions[selected_question].question)}
						<div class="bg-surface-2 mt-3 rounded-2xl px-5 py-4">
							<p class="label">{$t('design.preview')}</p>
							<p class="text-xl font-semibold">
								<RichText text={data.questions[selected_question].question} />
							</p>
						</div>
					{/if}
					<div class="mt-2 flex flex-col gap-1">
						<FormulaTools target={last_field} />
						<CodeEditor bind:code={data.questions[selected_question].code} />
					</div>
				{/key}
			</div>

			{#if data.questions[selected_question].image}
				<div class="flex flex-col items-start gap-3">
					<div class="max-h-72 overflow-hidden rounded-xl">
						<MediaComponent bind:src={image_url} css_classes="max-h-72 rounded-xl object-contain" />
					</div>
					<button
						type="button"
						class="btn btn-danger"
						onclick={() => {
							data.questions[selected_question].image = null;
						}}>{$t('design.remove_image')}</button
					>
				</div>
			{:else}
				{#await import('$lib/editor/uploader.svelte')}
					<Spinner my_20={false} />
				{:then c}
					<c.default
						bind:modalOpen={uppyOpen}
						{data}
						{selected_question}
						video_upload={true}
					/>
				{/await}
			{/if}

			<div>
				<span class="label">{$t('words.answer', { count: 2 })}</span>
				{#if type === QuizQuestionType.ABCD || type === QuizQuestionType.CHECK}
					{#await import('$lib/editor/ABCDEditorPart.svelte')}
						<Spinner my_20={false} />
					{:then c}
						<c.default bind:data bind:selected_question check_choice={type === QuizQuestionType.CHECK} />
					{/await}
				{:else if type === QuizQuestionType.RANGE}
					<RangeEditor bind:selected_question bind:data />
				{:else if type === QuizQuestionType.VOTING}
					{#await import('$lib/editor/VotingEditorPart.svelte')}
						<Spinner my_20={false} />
					{:then c}
						<c.default bind:data bind:selected_question />
					{/await}
				{:else if type === QuizQuestionType.TEXT}
					{#await import('$lib/editor/TextEditorPart.svelte')}
						<Spinner my_20={false} />
					{:then c}
						<c.default bind:data bind:selected_question />
					{/await}
				{:else if type === QuizQuestionType.ORDER}
					{#await import('$lib/editor/OrderEditorPart.svelte')}
						<Spinner my_20={false} />
					{:then c}
						<c.default bind:data bind:selected_question />
					{/await}
				{:else if type === QuizQuestionType.MATCH}
					{#await import('$lib/editor/MatchEditorPart.svelte')}
						<Spinner my_20={false} />
					{:then c}
						{#key unique}<c.default bind:data {selected_question} />{/key}
					{/await}
				{:else if type === QuizQuestionType.GAP}
					{#await import('$lib/editor/GapEditorPart.svelte')}
						<Spinner my_20={false} />
					{:then c}
						{#key unique}<c.default bind:data {selected_question} />{/key}
					{/await}
				{/if}
				{#if get_previews(data.questions[selected_question].answers).length > 0}
					<div class="bg-surface-2 mt-4 rounded-2xl px-5 py-4">
						<p class="label">{$t('design.preview')}</p>
						<ul class="flex flex-wrap gap-x-8 gap-y-3 text-lg font-semibold">
							{#each get_previews(data.questions[selected_question].answers) as preview}
								<li><RichText text={preview} plain /></li>
							{/each}
						</ul>
					</div>
				{/if}
			</div>
		</div>

		<aside class="flex flex-col gap-6 xl:py-2" aria-label={$t('design.q_settings')}>
			<div>
				<p class="label mb-1">{$t('design.q_type')}</p>
				<p class="text-secondary text-lg">{type_to_name[String(type)]}</p>
			</div>
			<div>
				<label class="label" for="q_time">{$t('design.answer_time')}</label>
				<input
					id="q_time"
					type="number"
					max="999"
					min="1"
					class="input max-w-32 text-lg font-bold"
					bind:value={data.questions[selected_question].time}
				/>
			</div>
			<label class="flex min-h-11 cursor-pointer items-center justify-between gap-4 font-semibold">
				<span>{$t('editor.hide_question_results')}</span>
				<span class="switch" class:switch-on={data.questions[selected_question].hide_results}
					><input
						type="checkbox"
						class="sr-only"
						bind:checked={data.questions[selected_question].hide_results}
					/></span
				>
			</label>
			<div class="border-base flex flex-col items-start border-t pt-3">
				<button type="button" class="link min-h-11" onclick={duplicate}>{$t('design.duplicate')}</button>
				<button type="button" class="link text-danger min-h-11" onclick={remove}>
					{$t('design.delete_q')}
				</button>
			</div>
		</aside>
	</div>
{/if}
