<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import ControllerCodeDisplay from '$lib/components/controller/code.svelte';
	import { getLocalization } from '$lib/i18n';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import { answer_style } from '$lib/answer_style';
	import { fade, scale } from 'svelte/transition';
	import { SocketGameControls } from '$lib/play/admin/socket_game_controls.ts';
	import type { GameState } from '$lib/play/admin/game_state';

	interface Props {
		game_pin: string;
		game_state: GameState;
		socket_game_controls: SocketGameControls;
		cqc_code: string;
	}

	let {
		game_pin,
		game_state = $bindable(),
		socket_game_controls,
		cqc_code = $bindable()
	}: Props = $props();

	let fullscreen_open = $state(false);
	const { t } = getLocalization();

	if (cqc_code === 'null') cqc_code = null;

	// Der PIN kommt als Text oder Zahl an
	const pin = String(game_pin);
	let player_count = $derived(game_state.players.length);
	let team_count = $derived(game_state.quiz_data?.teams ?? 0);
</script>

{#snippet name_button(player: { username: string })}
	<button
		onclick={() => socket_game_controls.kick_player(player.username, game_state.players)}
		class="bg-surface w-full rounded-2xl text-left leading-tight font-bold [overflow-wrap:anywhere] text-white transition hover:bg-[#ff7a8a] hover:text-[#14183a] hover:line-through {team_count
			? 'min-h-11 px-4 py-2 text-lg lg:text-[clamp(1.125rem,1.4vw,1.5rem)]'
			: 'min-h-15 px-5 py-3 text-xl lg:text-[clamp(1.25rem,1.8vw,2rem)]'}"
		title={$t('design.kick', { name: player.username })}
	>
		{player.username}
	</button>
{/snippet}

<div class="flex min-h-0 flex-1 flex-col md:flex-row">
	<section
		class="flex shrink-0 flex-col items-center gap-5 overflow-y-auto bg-[#4338ca] p-6 text-center md:w-[36%] md:max-w-[42rem] md:items-start md:p-[clamp(1.5rem,3vw,4rem)] md:text-left"
	>
		<button
			onclick={() => (fullscreen_open = true)}
			class="shrink-0 rounded-3xl bg-white p-4 transition hover:bg-[#dde0ee]"
			aria-label={$t('design.enlarge')}
			title={$t('design.enlarge')}
		>
			<img
				alt="QR-Code"
				src="/api/v1/utils/qr/{game_pin}"
				class="h-[min(40vh,24vw)] min-h-48 w-[min(40vh,24vw)] min-w-48 object-contain"
			/>
		</button>
		<p class="text-xl text-[#e4e3ff] lg:text-[clamp(1.25rem,1.8vw,2.25rem)]">
			{$t('design.or_go_to')}
			<strong class="[overflow-wrap:anywhere] text-white"
				>{window.location.host === 'classquiz.de'
					? 'cquiz.de'
					: `${window.location.host}/play`}</strong
			>
		</p>
		<div>
			<p class="text-xl text-[#e4e3ff] lg:text-[clamp(1.25rem,1.8vw,2.25rem)]">
				{$t('words.game_pin')}
			</p>
			<p
				class="font-display flex gap-[0.22em] text-[clamp(3.5rem,7vw,9rem)] leading-none font-extrabold tracking-[-0.02em] tabular-nums select-all"
				aria-label={pin}
			>
				<span>{pin.slice(0, 3)}</span><span>{pin.slice(3)}</span>
			</p>
		</div>
		{#if cqc_code}
			<div class="flex flex-wrap items-center gap-4">
				<p class="text-lg text-[#e4e3ff]">{$t('play_page.join_by_entering_code')}</p>
				<ControllerCodeDisplay code={cqc_code} />
			</div>
		{/if}
	</section>

	<section
		class="flex min-h-0 min-w-0 flex-1 flex-col gap-6 p-6 md:p-[clamp(1.5rem,3vw,4rem)] md:pb-6"
	>
		<div class="flex flex-wrap items-center justify-between gap-4">
			<h1 class="text-4xl font-extrabold lg:text-[clamp(2.5rem,3.6vw,4.5rem)]" role="status">
				{player_count === 0
					? $t('design.lobby_empty')
					: player_count === 1
						? $t('design.lobby_one')
						: $t('design.lobby_many', { n: player_count })}
			</h1>
			<button
				disabled={player_count < 1}
				onclick={() => socket_game_controls.start_game()}
				class="btn btn-lg min-h-15 bg-[#ffb020] px-8 text-xl text-[#14183a] hover:bg-[#ffc14d]"
			>
				{$t('admin_page.start_game')}
			</button>
		</div>

		{#if player_count > 0}
			{#if team_count}
				<div
					class="-m-1 grid min-h-0 auto-rows-max gap-4 overflow-y-auto p-1 sm:grid-cols-2 {team_count ===
					3
						? 'xl:grid-cols-3'
						: ''}"
				>
					{#each Array(team_count) as _, team}
						{@const members = game_state.players.filter(
							(p) => game_state.player_teams[p.username] === team
						)}
						<section class="rounded-2xl p-4" style={answer_style(null, team)}>
							<h2
								class="mb-3 flex items-center gap-3 text-xl font-bold lg:text-[clamp(1.25rem,1.8vw,2rem)]"
							>
								<AnswerShape index={team} class="h-[1em] w-[1em]" />
								<span class="flex-1">{$t(`design.team_${team}`)}</span>
								<span class="tabular-nums">{members.length}</span>
							</h2>
							<ul class="flex flex-wrap gap-2">
								{#each members as player (player.username)}
									<li in:scale={{ duration: 200, start: 0.8 }}>{@render name_button(player)}</li>
								{/each}
							</ul>
						</section>
					{/each}
				</div>
				<button
					type="button"
					class="btn btn-secondary self-start"
					onclick={() => socket_game_controls.mix_teams()}>{$t('design.team_mix')}</button
				>
			{:else}
				<ul
					class="-m-1 grid min-h-0 grid-cols-2 gap-3 overflow-y-auto p-1 lg:grid-cols-3 2xl:grid-cols-4"
				>
					{#each game_state.players as player (player.username)}
						<li in:scale={{ duration: 200, start: 0.8 }}>{@render name_button(player)}</li>
					{/each}
				</ul>
			{/if}
			<p class="text-secondary mt-auto text-lg">{$t('design.kick_hint')}</p>
		{:else}
			<p class="text-secondary text-2xl">{$t('design.nobody')}</p>
		{/if}
	</section>
</div>

{#if fullscreen_open}
	<button
		class="fixed inset-0 z-50 grid cursor-pointer place-items-center bg-[rgba(13,16,38,0.92)] p-6"
		transition:fade|global={{ duration: 80 }}
		onclick={() => (fullscreen_open = false)}
		aria-label={$t('words.close')}
	>
		<img
			alt="QR-Code"
			src="/api/v1/utils/qr/{game_pin}"
			class="h-[min(85vh,85vw)] w-[min(85vh,85vw)] rounded-3xl bg-white object-contain p-8"
		/>
	</button>
{/if}
