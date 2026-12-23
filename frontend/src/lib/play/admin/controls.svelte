<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { QuizQuestionType } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';
	import { SocketGameControls } from '$lib/play/admin/socket_game_controls.ts';
	import type { GameState } from '$lib/play/admin/game_state.ts';

	interface Props {
		socket_game_controls: SocketGameControls;
		game_token: string;
		game_state: GameState;
	}

	let { socket_game_controls, game_token, game_state = $bindable() }: Props = $props();
	const { t } = getLocalization();

	const show_solutions = () => {
		socket_game_controls.show_solutions();
		game_state.timer_res = '0';
	};

	let q = $derived(game_state.quiz_data.questions);
	let idx = $derived(game_state.selected_question);
	let is_last = $derived(idx + 1 === q.length);
	let is_slide = $derived(q[idx]?.type === QuizQuestionType.SLIDE);
	let time_up = $derived(game_state.timer_res === '0');
	let has_results = $derived(game_state.question_results !== null);
	let final_not_shown = $derived(
		JSON.stringify(game_state.final_results) === JSON.stringify([null])
	);
</script>

<div
	class="flex min-h-18 w-full flex-wrap items-center gap-x-6 gap-y-2 px-6 pt-4 text-lg font-semibold lg:px-10 lg:text-xl"
>
	{#if idx >= 0}
		<span class="shrink-0">{$t('design.question_of', { n: idx + 1, total: q.length })}</span>
	{/if}
	<div class="bg-surface h-3.5 min-w-24 flex-1 overflow-hidden rounded-full">
		{#if idx >= 0 && !time_up && !is_slide}
			<div
				class="h-full rounded-full bg-[#ffb020] transition-all duration-1000 ease-linear"
				style="width: {(100 * parseInt(game_state.timer_res)) / parseInt(q[idx].time)}%"
			></div>
		{/if}
	</div>

	{#if idx >= 0 && !is_slide && !has_results}
		<span
			class="font-display shrink-0 text-4xl leading-none font-extrabold tabular-nums lg:text-5xl"
			aria-label="{game_state.timer_res} {$t('design.seconds')}">{game_state.timer_res} s</span
		>
		<span class="text-secondary shrink-0">
			{$t('design.done_of', {
				n: game_state.answer_count,
				total: game_state.players.length
			})}
		</span>
	{/if}

	{#if game_state.control_visible}
	<div>
		{#if is_last && ((time_up && has_results) || is_slide)}
			{#if final_not_shown}
				<button
					onclick={() => socket_game_controls.get_final_results()}
					class="btn btn-ink btn-lg"
				>
					{$t('admin_page.get_final_results')}
				</button>
			{/if}

		{:else if time_up || idx === -1}
			{#if ((idx + 1 !== q.length && has_results) || idx === -1)}
				<button
					onclick={() => socket_game_controls.set_question_number(idx + 1)}
					class="btn btn-ink btn-lg"
				>
					{idx === -1 ? $t('design.show_first') : $t('admin_page.next_question', { question: idx + 2 })}
				</button>
			{/if}

			{#if !has_results && idx !== -1}
				{#if is_slide}
					<button
						onclick={() => socket_game_controls.set_question_number(idx + 1)}
						class="btn btn-ink btn-lg"
					>
						{$t('admin_page.next_question', { question: idx + 2 })}
					</button>

				{:else if q[idx]?.hide_results === true}
					<button
						onclick={() => {
							socket_game_controls.get_question_results(game_token, game_state.shown_question_now);
							setTimeout(() => socket_game_controls.set_question_number(idx + 1), 200);
						}}
						class="btn btn-ink btn-lg"
					>
						{$t('admin_page.next_question', { question: idx + 2 })}
					</button>

				{:else}
					<button
						onclick={() =>
							socket_game_controls.get_question_results(
								game_token,
								game_state.shown_question_now
							)}
						class="btn btn-ink btn-lg"
					>
						{$t('admin_page.show_results')}
					</button>
				{/if}
			{/if}

		{:else if idx !== -1}
			{#if is_slide}
				<button
					onclick={() => socket_game_controls.set_question_number(idx + 1)}
					class="btn btn-ink btn-lg"
				>
					{$t('admin_page.next_question', { question: idx + 2 })}
				</button>

			{:else}
				<button
					onclick={show_solutions}
					class="btn btn-ink btn-lg"
				>
					{$t('admin_page.stop_time_and_solutions')}
				</button>
			{/if}
		{/if}
	</div>
	{/if}
</div>
