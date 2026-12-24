<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<!--suppress ALL -->
<script lang="ts">
	import { socket } from '$lib/socket';
	import JoinGame from '$lib/play/join.svelte';
	import type { Answer, Question as QuestionType } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import ShowTitle from '$lib/play/title.svelte';
	import Question from '$lib/play/question.svelte';
	import { navbarVisible } from '$lib/stores.svelte.ts';
	import { footerVisible } from '$lib/stores.svelte';
	import ShowEndScreen from '$lib/play/admin/final_results.svelte';
	import KahootResults from '$lib/play/results_kahoot.svelte';
	import { getLocalization } from '$lib/i18n';
	import type { TeamScore } from '$lib/teams';
	import Cookies from 'js-cookie';
	import { get_foreground_color } from '$lib/helpers';
	import { onDestroy } from 'svelte';

	onDestroy(() => {
		navbarVisible.visible = true;
		footerVisible.visible = true;
	});
	
	footerVisible.visible = false;
	
	const { t } = getLocalization();

	interface Props {
		// Exports
		data: any;
	}

	let { data }: Props = $props();
	let { game_pin } = $state(data);

	// Types
	interface GameMeta {
		started: boolean;
	}

	let game_mode = $state();
	let final_results: Array<null> | Array<Array<PlayerAnswer>> = $state([null]);

	interface PlayerAnswer {
		username: string;
		answer: string;
		right: string;
	}

	// Variables init
	let question_index = $state('');
	let unique = $state({});
	navbarVisible.visible = false;
	let answer_results: Array<Answer> = $state();
	let gameData = $state();
	let solution: QuestionType = $state();
	let username = $state('');
	let scores = $state({});
	let gameMeta: GameMeta = $state({
		started: false
	});

	let question: Question = $state();
	let my_team: number | null = $state(null);
	let team_scores: TeamScore[] = $state([]);

	let preventReload = true;

	// Functions
	function restart() {
		unique = {};
	}

	const confirmUnload = (event: Event) => {
		if (preventReload) {
			event.preventDefault();
			// eslint-disable-next-line @typescript-eslint/ban-ts-comment
			// @ts-ignore
			event.returnValue = '';
		}
	};

	socket.on('time_sync', (data) => {
		socket.emit('echo_time_sync', data);
	});

	socket.on('connect', async () => {
		console.log('Connected!');
		const cookie_data = Cookies.get('joined_game');
		if (!cookie_data) {
			return;
		}
		const data = JSON.parse(cookie_data);
		username = data.username;
		socket.emit('rejoin_game', {
			old_sid: data.sid,
			username: data.username,
			game_pin: data.game_pin
		});
		const res = await fetch(`/api/v1/quiz/play/check_captcha/${game_pin}`);
		const json = await res.json();
		game_mode = json.game_mode;
	});

	// Socket-events
	socket.on('joined_game', (data) => {
		gameData = data;
		my_team = data.team ?? null;
		// eslint-disable-next-line no-undef
		plausible('Joined Game', { props: { game_id: gameData.game_id } });
		Cookies.set('joined_game', JSON.stringify({ sid: socket.id, username, game_pin }), {
			expires: 3600
		});
	});
	socket.on('teams', (teams) => {
		my_team = teams[username] ?? my_team;
	});
	socket.on('team_scores', (scores) => {
		team_scores = scores;
	});
	socket.on('rejoined_game', (data) => {
		gameData = data;
		my_team = data.team ?? null;
		if (data.started) {
			gameMeta.started = true;
		}
	});

	socket.on('game_not_found', () => {
		const cookie_data = Cookies.get('joined_game');
		if (cookie_data) {
			Cookies.remove('joined_game');
			window.location.reload();
			return;
		}
	});

	socket.on('set_question_number', (data) => {
		solution = undefined;
		restart();
		question = data.question;
		question_index = data.question_index;
		answer_results = undefined;
	});

	socket.on('start_game', () => {
		gameMeta.started = true;
	});

	socket.on('question_results', (data) => {
		restart();
		answer_results = data;
	});

	socket.on('username_already_exists', () => {
		window.alert($t('design.name_taken'));
	});

	socket.on('kick', () => {
		window.alert($t('design.kicked'));
		preventReload = false;
		game_pin = '';
		username = '';
		Cookies.set('kicked', 'value', { expires: 1 });
		window.location.reload();
	});
	socket.on('final_results', (data) => {
		final_results = data;
		Cookies.remove('joined_game');
	});

	socket.on('solutions', (data) => {
		solution = data;
	});

	// Eigene Hintergrundfarbe des Quiz: Schriftfarben passend zum Kontrast mitsetzen
	let custom_bg = $derived.by(() => {
		const color = gameData?.background_color;
		if (!color) return '';
		const text = get_foreground_color(color) === 'white' ? '#ffffff' : '#14183a';
		return `--bg: ${color}; --text-primary: ${text}; --text-secondary: ${text}; --text-muted: ${text}; --link: ${text}; color: ${text};`;
	});

	// The rest
</script>

<svelte:window onbeforeunload={confirmUnload} />
<svelte:head>
	<title>ClassQuiz - Play</title>
</svelte:head>
<div class="bg-base min-h-dvh w-full flex-1" style={custom_bg}>
	{#if !gameMeta.started && gameData === undefined}
		<JoinGame bind:game_pin bind:game_mode bind:username />
	{:else if JSON.stringify(final_results) !== JSON.stringify([null])}
		<ShowEndScreen bind:data={scores} show_final_results={true} {username} {team_scores} {my_team} />
	{:else if gameData !== undefined && question_index === ''}
		<ShowTitle
			title={gameData.title}
			description={gameData.description}
			cover_image={gameData.cover_image}
			team={my_team}
		/>
	{:else if gameMeta.started && gameData !== undefined && question_index !== '' && answer_results === undefined}
		{#key unique}
			<Question bind:game_mode bind:question {question_index} {solution} />
		{/key}
	{:else if gameMeta.started && answer_results !== undefined}
		{#if answer_results === null}
			<div class="flex min-h-dvh items-center justify-center px-6 text-center">
				<h1 class="text-4xl font-extrabold">{$t('admin_page.no_answers')}</h1>
			</div>
		{:else}
			{#key unique}
				<KahootResults
					{username}
					question_results={answer_results}
					is_voting={question?.type === QuizQuestionType.VOTING}
					{team_scores}
					{my_team}
					bind:scores
				/>
			{/key}
		{/if}
	{/if}
</div>
