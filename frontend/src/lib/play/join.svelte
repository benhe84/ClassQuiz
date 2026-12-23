<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { socket } from '$lib/socket';
	import { onDestroy, onMount } from 'svelte';
	import { browser } from '$app/environment';
	import { getLocalization } from '$lib/i18n';
	import Cookies from 'js-cookie';

	const { t } = getLocalization();

	interface Props {
		game_pin: string;
		game_mode: any;
		username: any;
	}

	let {
		game_pin = $bindable(),
		game_mode = $bindable(),
		username = $bindable()
	}: Props = $props();

	let custom_field = $state();
	let custom_field_value = $state();
	let captcha_enabled = $state();
	let hcaptchaSitekey = import.meta.env.VITE_HCAPTCHA;

	const recaptchaSitekey = import.meta.env.VITE_RECAPTCHA;
	let hcaptchaWidgetID: string | undefined;
	let joining = $state(false);

	const load_script = (src: string) =>
		new Promise<void>((resolve, reject) => {
			const script = document.createElement('script');
			script.src = src;
			script.async = true;
			script.onload = () => resolve();
			script.onerror = () => reject(new Error(`${src} could not be loaded`));
			document.head.append(script);
		});

	// Der Captcha-Dienst wird erst geladen, wenn das Spiel wirklich ein Captcha verlangt
	let captcha_ready: Promise<void> | undefined;
	const prepare_captcha = async () => {
		if (hcaptchaSitekey) {
			await load_script('https://js.hcaptcha.com/1/api.js?render=explicit');
			hcaptchaWidgetID = window.hcaptcha.render('hcaptcha', {
				sitekey: hcaptchaSitekey,
				size: 'invisible',
				theme: 'dark'
			});
		} else if (recaptchaSitekey) {
			await load_script(`https://www.google.com/recaptcha/api.js?render=${recaptchaSitekey}`);
			await new Promise<void>((resolve) => window.grecaptcha.ready(resolve));
		}
	};

	const get_captcha_token = async (): Promise<string | undefined> => {
		if (!captcha_enabled) return undefined;
		captcha_ready ??= prepare_captcha();
		await captcha_ready;
		if (hcaptchaSitekey) {
			const { response } = await window.hcaptcha.execute(hcaptchaWidgetID, { async: true });
			return response;
		}
		if (recaptchaSitekey) {
			return await window.grecaptcha.execute(recaptchaSitekey, { action: 'submit' });
		}
		return undefined;
	};

	onMount(prefetch_username);

	async function prefetch_username() {
		const res = await fetch('/api/v1/users/me');
		if (res.status !== 200) return;
		const json = await res.json();
		username = json.username;
	}

	const set_game_pin = async () => {
		let process_var;
		try {
			process_var = process;
		} catch {
			process_var = { env: { API_URL: undefined } };
		}
		const res = await fetch(
			`${process_var.env.API_URL ?? ''}/api/v1/quiz/play/check_captcha/${game_pin}`
		);
		const json = await res.json();
		game_mode = json.game_mode;
		if (res.status === 200) {
			captcha_enabled = json.enabled;
			custom_field = json.custom_field;
		}
		if (res.status === 404) {
			if (browser) alert($t('design.game_not_found'));
			game_pin = '';
			return;
		}
		if (res.status !== 200) {
			alert($t('words.error'));
			return;
		}
	};

	$effect(() => {
		if (game_pin.length > 5) set_game_pin();
	});

	const setUsername = async (e: Event) => {
		e.preventDefault();
		if (joining || username.length <= 3) return;
		if (Cookies.get('kicked')) {
			console.log("%cYou're Banned!", 'font-size:6rem');
			return;
		}
		joining = true;
		try {
			const captcha = await get_captcha_token();
			socket.emit('join_game', {
				username,
				game_pin,
				captcha,
				custom_field: custom_field ? custom_field_value : undefined
			});
			// Nach einer Ablehnung (z. B. Name vergeben) soll man es erneut versuchen können
			setTimeout(() => (joining = false), 1500);
		} catch (error) {
			console.error(error);
			captcha_ready = undefined;
			joining = false;
			alert($t('design.captcha_failed'));
		}
	};

	const on_captcha_failed = () => {
		joining = false;
		if (hcaptchaWidgetID !== undefined) window.hcaptcha.reset(hcaptchaWidgetID);
		alert($t('design.captcha_failed'));
	};
	const on_game_not_found = () => {
		game_pin = '';
		alert($t('design.game_not_found'));
	};
	socket.on('captcha_failed', on_captcha_failed);
	socket.on('game_not_found', on_game_not_found);
	onDestroy(() => {
		socket.off('captcha_failed', on_captcha_failed);
		socket.off('game_not_found', on_game_not_found);
	});

	$effect(() => {
		const cleaned = game_pin.replace(/\D/g, '');
		if (game_pin.replace(/\D/g, '') === game_pin) return;
		game_pin = cleaned;
	});
</script>

<div class="join-bg relative flex min-h-dvh w-full justify-center overflow-hidden px-6 pt-8 pb-72 sm:items-center sm:pt-16">
	<svg
		class="pointer-events-none absolute bottom-0 left-1/2 w-[390px] -translate-x-1/2 sm:w-[520px]"
		viewBox="0 0 390 260"
		aria-hidden="true"
	>
		<circle cx="50" cy="210" r="92" fill="#6d63f0" />
		<path d="M186 120l78 140H108z" fill="#ffb020" />
		<rect x="262" y="174" width="104" height="104" rx="16" fill="#0f766e" />
		<path d="M316 52h32v28h28v32h-28v28h-32v-28h-28V80h28z" fill="#ff7a8a" />
	</svg>

	<div class="relative flex w-full max-w-sm flex-col gap-6">
		<a href="/" class="font-display text-xl font-extrabold">ClassQuiz</a>

		{#if game_pin === '' || game_pin.length < 6}
			<h1 class="mt-4 text-[2.75rem] leading-[1.04] font-extrabold tracking-[-0.03em]">
				{$t('design.enter_pin')}
			</h1>
			<div class="rounded-[1.25rem] bg-white p-5 text-[#14183a]">
				<label for="game_pin" class="mb-2 block font-bold">{$t('words.game_pin')}</label>
				<!-- svelte-ignore a11y_autofocus -->
				<input
					id="game_pin"
					class="h-16 w-full rounded-xl border-2 border-[#8a8fb0] bg-white px-4 text-center text-3xl font-extrabold tracking-[0.3em] tabular-nums"
					bind:value={game_pin}
					maxlength="6"
					inputmode="numeric"
					autocomplete="off"
					autofocus
					aria-describedby="pin_hint"
				/>
				<p id="pin_hint" class="mt-2 text-[#3c4166]">{$t('design.pin_hint')}</p>
			</div>
		{:else}
			<h1 class="mt-4 text-[2.75rem] leading-[1.04] font-extrabold tracking-[-0.03em]">
				{$t('design.your_name')}
			</h1>
			<form
				onsubmit={setUsername}
				class="flex flex-col gap-4 rounded-[1.25rem] bg-white p-5 text-[#14183a]"
			>
				<div>
					<label for="player_name" class="mb-2 block font-bold">{$t('words.name')}</label>
					<!-- svelte-ignore a11y_autofocus -->
					<input
						id="player_name"
						class="h-14 w-full rounded-xl border-2 border-[#8a8fb0] bg-white px-4 text-xl font-semibold"
						bind:value={username}
						maxlength="17"
						autocomplete="off"
						autofocus
						aria-describedby="name_hint"
					/>
					<p id="name_hint" class="mt-1.5 text-[#3c4166]">{$t('design.name_hint')}</p>
				</div>
				{#if custom_field}
					<div>
						<label for="custom_field_value" class="mb-2 block font-bold">{custom_field}</label>
						<input
							id="custom_field_value"
							class="h-14 w-full rounded-xl border-2 border-[#8a8fb0] bg-white px-4 text-xl font-semibold"
							bind:value={custom_field_value}
						/>
					</div>
				{/if}
				<button
					type="submit"
					disabled={joining || !username || username.length <= 3}
					class="h-14 rounded-xl bg-[#14183a] text-lg font-bold text-white transition hover:bg-[#262b55] disabled:cursor-not-allowed disabled:opacity-45"
				>
					{$t('design.join')}
				</button>
			</form>
			<p class="text-lg">{$t('words.game_pin')} <strong class="tabular-nums">{game_pin}</strong></p>
		{/if}
	</div>
</div>

<div id="hcaptcha"></div>
