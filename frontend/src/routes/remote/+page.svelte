<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import CodeBlock from '$lib/components/CodeBlock.svelte';
	import PartsSolution from '$lib/components/PartsSolution.svelte';
	import { page } from '$app/state';
	import { socket } from '$lib/socket';
	import type { QuizData } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types.js';
	import Spinner from '$lib/Spinner.svelte';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import { onDestroy } from 'svelte';
	import { getLocalization } from '$lib/i18n';
	import { footerVisible, navbarVisible } from '$lib/stores.svelte.ts';

	const data = {
		game_pin: page.url.searchParams.get('game_pin'),
		game_id: page.url.searchParams.get('game_id')
	};

	navbarVisible.visible = false;
	footerVisible.visible = false;
	onDestroy(() => {
		navbarVisible.visible = true;
		footerVisible.visible = true;
	});

	const { t } = getLocalization();
	let timer_interval: NodeJS.Timeout;
	let timer_res = $state(undefined);
	let selected_question = $state(-1);
	let game_started = $state(false);
	let question_results = $state();
	let final_results = $state([null]);
	let warnToLeave = true;
	let dataexport_download_a: HTMLAnchorElement = $state();

	let players: Array<{ sid: string; username: string }> = $state([]);

	let game_data: QuizData = $state();
	let shown_question_now: number;
	let control_visible = $state(false);

	if (!data.game_id || !data.game_pin) {
		console.log('Error!');
	} else {
		socket.emit('register_as_remote', data);
	}

	const timer = (time: string) => {
		let seconds = Number(time);
		timer_interval = setInterval(() => {
			if (timer_res === '0') {
				clearInterval(timer_interval);
				// socket.emit('show_solutions', {});
				return;
			} else {
				seconds--;
			}

			timer_res = seconds.toString();
		}, 1000);
	};

	const confirmUnload = (e: Event) => {
		if (warnToLeave) {
			e.preventDefault();
			// eslint-disable-next-line @typescript-eslint/ban-ts-comment
			// @ts-ignore
			e.returnValue = '';
		}
	};

	const set_question_number = (q_number: number) => {
		socket.emit('set_question_number', q_number.toString());
	};

	const start_game = () => {
		socket.emit('start_game', '');
	};

	const get_question_results = () => {
		socket.emit('get_question_results', {
			question_number: shown_question_now
		});
	};

	const show_solutions = () => {
		socket.emit('show_solutions', {});
	};
	const get_final_results = () => {
		socket.emit('get_final_results', {});
	};

	const request_answer_export = async (e: Event) => {
		e.preventDefault();
		socket.emit('get_export_token');
	};

	const get_already_joined_players = async () => {
		const res = await fetch(
			`/api/v1/live/players?game_pin=${data.game_pin}&game_id=${data.game_id}`
		);
		if (res.ok) {
			players = await res.json();
		}
	};
	let active = $derived(game_data?.questions?.[selected_question]);
	let is_slide = $derived(active?.type === QuizQuestionType.SLIDE);
	let is_last = $derived(selected_question + 1 === game_data?.questions?.length);
	let is_final = $derived(JSON.stringify(final_results) !== JSON.stringify([null]));

	socket.on('solutions', (_) => {
		timer_res = '0';
		clearInterval(timer_interval);
	});
	socket.on('question_results', (_) => {
		timer_res = '0';
		clearInterval(timer_interval);
	});
	socket.on('registered_as_admin', (data) => {
		game_data = JSON.parse(data.game);
	});

	socket.on('start_game', (_) => {
		game_started = true;
	});

	socket.on('control_visibility', (data) => {
		control_visible = data.visible;
	});

	socket.on('question_results', (data) => {
		try {
			question_results = typeof data === 'string' ? JSON.parse(data) : data;
			timer_res = '0';
		} catch {
			question_results = undefined;
		}
	});
	socket.on('set_question_number', (data) => {
		timer_res = '0';
		clearInterval(timer_interval);
		question_results = null;
		shown_question_now = data.question_index;
		timer_res = game_data.questions[data.question_index].time;
		selected_question = selected_question + 1;
		timer(timer_res);
	});

	socket.on('final_results', (data) => {
		// data = JSON.parse(data);
		final_results = data;
	});

	socket.on('everyone_answered', (_) => {
		timer_res = '0';
	});

	socket.on('export_token', (int_data) => {
		warnToLeave = false;
		dataexport_download_a.href = `/api/v1/quiz/export_data/${int_data}?ts=${new Date().getTime()}&game_pin=${
			game_data.game_pin
		}`;
		dataexport_download_a.click();
		setTimeout(() => {
			warnToLeave = true;
		}, 200);
	});

	socket.on('player_joined', (data) => {
		players = [...players, data];
	});
</script>

<svelte:window onbeforeunload={confirmUnload} />
<svelte:head>
	<title>ClassQuiz - {$t('design.remote')}</title>
</svelte:head>

{#snippet big_button(label: string, onclick: (e: MouseEvent) => void)}
	<button type="button" {onclick} class="btn btn-primary min-h-24 w-full rounded-2xl text-2xl">{label}</button>
{/snippet}

<div class="mx-auto flex min-h-dvh w-full max-w-xl flex-1 flex-col gap-6 px-4 py-6">
	<header class="flex items-center justify-between gap-4">
		<h1 class="text-2xl font-extrabold">{$t('design.remote')}</h1>
		<span class="chip">{$t('words.pin')} {data.game_pin}</span>
	</header>

	{#if !game_data}
		<div class="m-auto flex flex-col items-center gap-4">
			<Spinner my_20={false} />
			<p>{$t('design.connecting')}</p>
		</div>
	{:else}
		<section class="card flex flex-1 flex-col gap-4">
			{#if !game_started}
				<h2 class="section-title">{@html game_data.title}</h2>
				{#await get_already_joined_players()}
					<Spinner my_20={false} />
				{:then _}
					<p class="text-secondary">
						{players.length === 1
							? $t('play_page.players_waiting', { count: players.length })
							: $t('play_page.players_waiting_plural', { count: players.length })}
					</p>
					<ul class="flex flex-wrap gap-2">
						{#each players as player}<li class="chip text-base">{player.username}</li>{/each}
					</ul>
				{/await}
			{:else if selected_question === -1}
				<h2 class="section-title">{@html game_data.title}</h2>
				<p class="text-secondary">{@html game_data.description}</p>
			{:else if active.type === QuizQuestionType.SLIDE}
				{#await import('$lib/play/admin/slide.svelte')}
					<Spinner my_20={false} />
				{:then c}
					<c.default question={active} />
				{/await}
			{:else}
				<div class="flex items-baseline justify-between gap-4">
					<p class="text-secondary font-semibold">
						{$t('design.question_of', {
							n: selected_question + 1,
							total: game_data.questions.length
						})}
					</p>
					<p class="font-display text-4xl font-extrabold tabular-nums">{timer_res}</p>
				</div>
				<h2 class="text-2xl font-bold"><RichText text={active.question} /></h2>
				<CodeBlock code={active.code} class="text-sm" />
				{#if active.image}
					<img
						src="/api/v1/storage/download/{active.image}"
						class="max-h-[20vh] self-start rounded-xl object-contain"
						alt=""
					/>
				{/if}
				{#if [QuizQuestionType.ABCD, QuizQuestionType.CHECK, QuizQuestionType.VOTING].includes(active.type)}
					<ul class="flex flex-col gap-2">
						{#each active.answers as answer, i}
							<li
								class="answer-tile py-3"
								style={answer_style(answer.color, i)}
								class:opacity-45={active.type !== QuizQuestionType.VOTING && !answer.right}
							>
								<AnswerShape index={i} />
								<span class="min-w-0 flex-1"><RichText text={answer.answer} plain /></span>
								{#if answer.right}✓{/if}
							</li>
						{/each}
					</ul>
				{/if}
				<PartsSolution question={active} />
				{#if timer_res === '0' && !is_final && active.type === QuizQuestionType.VOTING && question_results}
					{#await import('$lib/play/admin/voting_results.svelte')}
						<Spinner my_20={false} />
					{:then c}
						<c.default data={question_results} question={active} />
					{/await}
				{/if}
			{/if}
		</section>

		{#if !game_started}
			{@render big_button($t('admin_page.start_game'), start_game)}
		{:else if is_last && ((timer_res === '0' && question_results !== null) || is_slide)}
			{#if is_final}
				{@render big_button($t('admin_page.export_results'), request_answer_export)}
			{:else}
				{@render big_button($t('admin_page.get_final_results'), get_final_results)}
			{/if}
		{:else if selected_question === -1}
			{@render big_button($t('design.show_first'), () => set_question_number(0))}
		{:else if is_slide || (timer_res === '0' && question_results !== null)}
			{@render big_button(
				$t('admin_page.next_question', { question: selected_question + 2 }),
				() => set_question_number(selected_question + 1)
			)}
		{:else if timer_res === '0'}
			{@render big_button($t('admin_page.show_results'), get_question_results)}
		{:else}
			{@render big_button($t('admin_page.stop_time_and_solutions'), show_solutions)}
		{/if}

		<button
			type="button"
			class="btn btn-secondary w-full"
			onclick={() => {
				socket.emit('set_control_visibility', { visible: !control_visible });
			}}
		>
			{control_visible ? $t('design.hide_controls') : $t('design.show_controls')}
		</button>
	{/if}
</div>

<a href="#export" bind:this={dataexport_download_a} class="hidden">Download</a>
