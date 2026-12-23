<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { run } from 'svelte/legacy';

	import type { EditorData } from '../quiz_types';
	import Spinner from '../Spinner.svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		selected_question: number;
		data: EditorData;
	}

	let { selected_question, data = $bindable() }: Props = $props();

	let question = data.questions[selected_question];
	if (question.answers.max === undefined || question.answers.min_correct === undefined) {
		question.answers = {
			max: 10,
			min: 0,
			max_correct: 7,
			min_correct: 3
		};
	}

	let answer = question.answers;
	let range_arr = $state([answer.min_correct, answer.max_correct]);
	run(() => {
		data.questions[selected_question].answers.min_correct = range_arr[0];
	});
	run(() => {
		data.questions[selected_question].answers.max_correct = range_arr[1];
	});
	run(() => {
		data.questions[selected_question].answers.min =
			data.questions[selected_question].answers.min === null
				? 0
				: data.questions[selected_question].answers.min;
	});
	run(() => {
		data.questions[selected_question].answers.max =
			data.questions[selected_question].answers.max === null
				? 0
				: data.questions[selected_question].answers.max;
	});

	function sleep(ms) {
		return new Promise((resolve) => setTimeout(resolve, ms));
	}
</script>

<div class="flex flex-col gap-6">
	<div class="flex gap-4">
		<div>
			<label class="label" for="range_min">{$t('design.range_from')}</label>
			<input
				id="range_min"
				type="number"
				class="input w-28 text-lg font-bold"
				max={data.questions[selected_question].answers.max - 2}
				bind:value={data.questions[selected_question].answers.min}
			/>
		</div>
		<div>
			<label class="label" for="range_max">{$t('design.range_to')}</label>
			<input
				id="range_max"
				type="number"
				class="input w-28 text-lg font-bold"
				min={data.questions[selected_question].answers.min + 2}
				bind:value={data.questions[selected_question].answers.max}
			/>
		</div>
	</div>
	<div>
		<p class="label">{$t('design.range_right')}</p>
		{#await import('svelte-range-slider-pips')}
			<Spinner my_20={false} />
		{:then c}
			{#await sleep(100)}
				<Spinner my_20={false} />
			{:then _}
				<c.default
					bind:values={range_arr}
					bind:min={data.questions[selected_question].answers.min}
					bind:max={data.questions[selected_question].answers.max}
					pips
					float
					all="label"
					range
				/>
			{/await}
		{/await}
	</div>
</div>
