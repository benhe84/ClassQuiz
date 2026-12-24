<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import { getLocalization } from '$lib/i18n';
	import { socket } from './socket';
	import { QuizQuestionType } from '$lib/quiz_types';
	import Spinner from '$lib/Spinner.svelte';
	import Controls from '$lib/play/admin/controls.svelte';
	import Question from '$lib/play/admin/question.svelte';
	import { fit } from '$lib/fit';
	import { SocketGameControls } from '$lib/play/admin/socket_game_controls.ts';
	import type { IGameState } from '$lib/play/admin/game_state.ts';

	const { t } = getLocalization();

	let final_results_clicked = $state(false);
	let timer_interval: NodeJS.Timeout;

	interface Props {
		game_token: string;
		game_state: IGameState;
	}

	let { game_token, game_state = $bindable() }: Props = $props();
	let active_question = $derived(game_state.quiz_data.questions[game_state.selected_question]);

	socket.on('get_question_results', () => {
		console.log('get_question_results');
	});
	socket.on('set_question_number', (data) => {
		game_state.timer_res = '0';
		game_state.question_results = null;
		game_state.shown_question_now = data.question_index;
		game_state.timer_res = game_state.quiz_data.questions[data.question_index].time;
		game_state.selected_question = game_state.selected_question + 1;
		game_state.answer_count = 0;

		clearInterval(timer_interval);
		timer(game_state.timer_res);
	});

	socket.on('solutions', (_) => {
		game_state.timer_res = '0';
		clearInterval(timer_interval);
	});

	socket.on('final_results', (data) => {
		final_results_clicked = true;
		game_state.timer_res = '0';
		game_state.final_results = data;
	});

	socket.on('everyone_answered', (_) => {
		game_state.timer_res = '0';
	});

	socket.on('question_results', (data) => {
		game_state.question_results = data;
		game_state.timer_res = '0';
	});

	socket.on('player_answer', (_) => {
		game_state.answer_count += 1;
	});

	const timer = (time: string) => {
		let seconds = Number(time);
		timer_interval = setInterval(() => {
			if (game_state.timer_res === '0') {
				clearInterval(timer_interval);
				return;
			} else {
				seconds--;
			}

			game_state.timer_res = seconds.toString();
		}, 1000);
	};

	const socket_game_controls: SocketGameControls = new SocketGameControls(socket);
</script>

<Controls {socket_game_controls} {game_token} bind:game_state />

<div class="flex min-h-0 w-full flex-1 flex-col px-6 py-6 lg:px-10">
	{#if game_state.selected_question === -1}
		<div class="m-auto flex max-w-5xl flex-col items-center gap-6 text-center">
			{#if game_state.quiz_data.cover_image}
				<img
					class="max-h-[35vh] w-auto rounded-3xl"
					src="/api/v1/storage/download/{game_state.quiz_data.cover_image}"
					alt=""
				/>
			{/if}
			<h1 class="text-5xl font-extrabold lg:text-7xl">{@html game_state.quiz_data.title}</h1>
			{#if game_state.quiz_data.description}
				<p class="text-secondary text-2xl">{@html game_state.quiz_data.description}</p>
			{/if}
		</div>
	{:else if game_state.timer_res !== undefined && !final_results_clicked && !game_state.question_results}
		{#if active_question.type === QuizQuestionType.SLIDE}
			{#await import('$lib/play/admin/slide.svelte')}
				<Spinner my_20={false} />
			{:then c}
				<c.default question={active_question} />
			{/await}
		{:else}
			<Question
				quiz_data={game_state.quiz_data}
				selected_question={game_state.selected_question}
				timer_res={game_state.timer_res}
			/>
		{/if}
	{/if}

	{#if game_state.timer_res === '0' && JSON.stringify(game_state.final_results) === JSON.stringify( [null] ) && active_question?.type !== QuizQuestionType.SLIDE && game_state.question_results !== null && active_question?.hide_results !== true}
		{#if game_state.question_results === undefined}
			{#if !final_results_clicked}
				<h1 class="m-auto text-5xl font-extrabold">{$t('admin_page.no_answers')}</h1>
			{/if}
		{:else if active_question.type === QuizQuestionType.VOTING}
			{#await import('$lib/play/admin/voting_results.svelte')}
				<Spinner />
			{:then c}
				<div
					use:fit
					class="mx-auto flex min-h-0 w-full max-w-6xl flex-1 flex-col justify-center-safe gap-8 overflow-y-auto"
				>
					<h1 class="text-[length:calc(var(--fit)*2.5rem)] font-bold [overflow-wrap:anywhere]">
						<RichText text={active_question.question} />
					</h1>
					<c.default data={game_state.question_results} question={active_question} />
				</div>
			{/await}
		{:else}
			{#await import('$lib/play/admin/results.svelte')}
				<Spinner />
			{:then c}
				<c.default
					bind:data={game_state.player_scores}
					question={active_question}
					new_data={game_state.question_results}
					team_scores={game_state.team_scores}
				/>
			{/await}
		{/if}
	{/if}
</div>
