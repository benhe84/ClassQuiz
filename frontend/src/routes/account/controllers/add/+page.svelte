<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import AuthCard from '$lib/components/AuthCard.svelte';
	import { getLocalization } from '$lib/i18n';
	import { goto } from '$app/navigation';
	import type { PageData } from './$types';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
	let input_data = $state({
		player_name: data.username,
		name: ''
	});

	let isValid = $derived(input_data.name.length !== 0 && input_data.player_name.length !== 0);
	let isSubmitting = false;

	const submit = async (e: Event) => {
		e.preventDefault();
		if (!isValid) {
			return;
		}
		const res = await fetch('/api/v1/box-controller/web/setup', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify(input_data)
		});
		if (res.ok) {
			const json = await res.json();
			goto(`/account/controllers/add/wait?id=${json.id}&code=${json.code}`);
		}
	};
</script>

{#snippet footer()}
	<a href="/controller" class="link">{$t('design.what_controller')}</a>
{/snippet}

<AuthCard title={$t('controllers.add_new_controller')} {footer}>
	<form onsubmit={submit} class="flex flex-col gap-5">
		<div>
			<label for="player_name" class="label">{$t('controllers.player_name')}</label>
			<input id="player_name" name="player_name" type="text" class="input" bind:value={input_data.player_name} />
		</div>
		<div>
			<label for="name" class="label">{$t('controllers.controller_name')}</label>
			<input id="name" name="name" type="text" class="input" bind:value={input_data.name} />
		</div>
		<button class="btn btn-primary btn-lg w-full" disabled={!isValid || isSubmitting} type="submit">
			{$t('design.add')}
		</button>
	</form>
</AuthCard>
