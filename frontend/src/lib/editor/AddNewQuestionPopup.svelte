<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Answers, Question } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { onMount } from 'svelte';
	import { fade } from 'svelte/transition';
	import { getLocalization } from '$lib/i18n';


	interface Props {
		questions: Question[];
		open: boolean;
		selected_question: number;
	}

	let { questions = $bindable(), open = $bindable(), selected_question = $bindable() }: Props = $props();

	const { t } = getLocalization();
	onMount(() => {
		document.body.addEventListener('keydown', close_start_game_if_esc_is_pressed);
	});
	const close_start_game_if_esc_is_pressed = (key: KeyboardEvent) => {
		if (key.code === 'Escape') {
			open = false;
		}
	};
	const on_parent_click = (e: Event) => {
		if (e.target === e.currentTarget) {
			open = false;
		}
	};

	const question_types: {
		name: string;
		description: string;
		answers: Answers;
		type: QuizQuestionType;
		time?: string;
	}[] = [
		{
			name: $t('words.multiple_choice'),
			description: $t('editor.abcd_description'),
			answers: [],
			type: QuizQuestionType.ABCD
		},
		{
			name: $t('words.voting'),
			description: $t('editor.voting_description'),
			answers: [],
			type: QuizQuestionType.VOTING
		},
		{
			name: $t('words.check_choice'),
			description: $t('editor.check_choice_description'),
			answers: [],
			type: QuizQuestionType.CHECK
		},
		{
			name: $t('words.order'),
			description: $t('editor.order_description'),
			answers: [],
			type: QuizQuestionType.ORDER
		},
		{
			name: $t('design.match'),
			description: $t('design.match_description'),
			answers: [],
			type: QuizQuestionType.MATCH,
			time: '60'
		},
		{
			name: $t('design.gap_text'),
			description: $t('design.gap_description'),
			answers: { text: '', word_bank: true, wrong_words: [], case_sensitive: false, is_code: false },
			type: QuizQuestionType.GAP,
			time: '60'
		},
		{
			name: $t('words.text'),
			description: $t('editor.text_description'),
			answers: [],
			type: QuizQuestionType.TEXT
		},
		{
			name: $t('words.range'),
			description: $t('editor.range_description'),
			answers: {
				max: 10,
				min: 0,
				max_correct: 7,
				min_correct: 3
			},
			type: QuizQuestionType.RANGE
		}
	];

	const add_question = (index: number) => {
		const empty_question: Question = {
			type: question_types[index].type,
			// Lesen und Zuordnen dauert länger als Antippen
			time: question_types[index].time ?? '20',
			question: '',
			image: undefined,
			answers: question_types[index].answers
		};
		questions = [...questions, { ...empty_question }];
		selected_question = questions.length - 1;
		open = false;
	};
</script>

<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<div class="modal-backdrop" onclick={on_parent_click} transition:fade={{ duration: 100 }}>
	<div class="modal flex max-w-3xl flex-col gap-5" role="dialog" aria-modal="true">
		<div class="flex items-center justify-between gap-4">
			<h1 class="text-2xl font-bold">{$t('design.choose_type')}</h1>
			<button type="button" onclick={() => (open = false)} class="icon-btn -mr-2" aria-label={$t('words.close')}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button>
		</div>
		<div class="grid gap-3 sm:grid-cols-2">
			{#each question_types as qt, i}
				<button
					type="button"
					class="border-base hover:bg-surface-2 rounded-2xl border-2 p-4 text-left transition"
					onclick={() => add_question(i)}
				>
					<span class="block text-lg font-bold">{qt.name}</span>
					<span class="text-secondary block text-[0.9375rem]">{qt.description}</span>
				</button>
			{/each}
		</div>
		<p class="text-secondary">
			{$t('editor.need_more_help')}
			<a href="/docs/quiz/question-types" target="_blank" class="link">{$t('editor.visit_docs')}</a>
		</p>
	</div>
</div>
