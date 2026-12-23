<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { PageData } from './$types';
	import { SaveStatus } from './commons';
	import SaveIndicator from './SaveIndicator.svelte';
	import Spinner from '$lib/Spinner.svelte';
	import Cookies from 'js-cookie';
	import { browser } from '$app/environment';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();
	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
	const controller = $state(data.controller);

	let newest_version: string | undefined = $state(undefined);

	let saved_status = $state(SaveStatus.Unchanged);

	let save_player_timer;
	const save_player_name_debounce = () => {
		clearTimeout(save_player_timer);
		save_player_timer = setTimeout(save_names, 750);
	};

	const save_names = async () => {
		if (!browser) {
			return;
		}
		saved_status = SaveStatus.Saving;
		const res = await fetch(`/api/v1/box-controller/web/modify`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				id: controller.id,
				player_name: controller.player_name,
				name: controller.name
			})
		});
		if (res.ok) {
			saved_status = SaveStatus.Saved;
		} else {
			saved_status = SaveStatus.Error;
		}
	};
	const get_latest_version = async () => {
		if (!browser) {
			return;
		}
		const cookie_data = Cookies.get('latest_cqc_version');
		if (cookie_data) {
			newest_version = cookie_data;
			return;
		}
		const res = await fetch(
			'https://api.github.com/repos/mawoka-myblock/ClassQuizController/releases'
		);
		const json = await res.json();
		newest_version = json[0].tag_name.replace('v', '');
		Cookies.set('latest_cqc_version', newest_version, { path: '', expires: 3600 });
	};

	const allow_update_to_version = async () => {
		if (newest_version === controller.os_version) {
			return;
		}
		let wanted_version;
		if (newest_version === controller.wanted_os_version) {
			wanted_version = controller.os_version;
		} else {
			wanted_version = newest_version;
		}
		await fetch('/api/v1/box-controller/web/set_update', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({ id: controller.id, version: wanted_version })
		});
		window.location.reload();
	};
</script>

<div class="page page-narrow flex flex-col gap-7">
	<div>
		<a href="/account/controllers" class="link">ClassQuiz-Controller</a>
		<h1 class="page-title mt-2">{controller.name}</h1>
	</div>
	<div class="card flex flex-col gap-5">
		<div>
			<label class="label" for="c_name">{$t('controllers.controller_name')}</label>
			<input id="c_name" class="input" bind:value={controller.name} onkeyup={save_player_name_debounce} />
		</div>
		<div>
			<label class="label" for="c_player">{$t('controllers.player_name')}</label>
			<input id="c_player" class="input" bind:value={controller.player_name} onkeyup={save_player_name_debounce} />
		</div>
		<SaveIndicator status={saved_status} />
	</div>
	<section class="card flex flex-col items-start gap-4">
		<h2 class="section-title">{$t('words.update')}</h2>
		{#await get_latest_version()}
			<Spinner my_20={false} />
		{:then _}
			<p>
				{$t('controllers.version_overview', {
					newest_version,
					current_version: controller.os_version
				})}
			</p>
		{:catch _}
			<p>{$t('words.unknown')}</p>
		{/await}
		{#if newest_version && controller.os_version}
			<button
				class="btn btn-primary"
				disabled={newest_version === controller.os_version}
				onclick={allow_update_to_version}
			>
				{#if newest_version === controller.os_version}
					{$t('controllers.already_latest_version')}
				{:else if newest_version === controller.wanted_os_version}
					{$t('controllers.cancel_update')}
				{:else}
					{$t('controllers.update_from_to', {
						newest_version,
						current_version: controller.os_version
					})}
				{/if}
			</button>
		{/if}
	</section>
</div>
