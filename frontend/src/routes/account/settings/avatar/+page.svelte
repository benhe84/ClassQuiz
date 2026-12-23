<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { fade } from 'svelte/transition';
	import Spinner from '$lib/Spinner.svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	const item_count = {
		skin_color: 7,
		top_type: 35,
		hair_color: 10,
		facial_hair_type: 6,
		facial_hair_color: 10,
		mouth_type: 12,
		eyebrow_type: 13,
		accessories_type: 7,
		hat_color: 15,
		clothe_type: 9,
		clothe_color: 15,
		clothe_graphic_type: 11
	};

	const translation_map = {
		skin_color: $t('avatar_settings.skin_color'),
		top_type: $t('avatar_settings.top_type'),
		hair_color: $t('avatar_settings.hair_color'),
		facial_hair_type: $t('avatar_settings.facial_hair_type'),
		facial_hair_color: $t('avatar_settings.facial_hair_color'),
		mouth_type: $t('avatar_settings.mouth_type'),
		eyebrow_type: $t('avatar_settings.eyebrow_type'),
		accessories_type: $t('avatar_settings.accessories_type'),
		hat_color: $t('avatar_settings.hat_color'),
		clothe_type: $t('avatar_settings.clothe_type'),
		clothe_color: $t('avatar_settings.clothe_color'),
		clothe_graphic_type: $t('avatar_settings.clothe_graphic_type')
	};

	let data = $state({
		skin_color: 0,
		top_type: 0,
		hair_color: 0,
		facial_hair_type: 0,
		facial_hair_color: 0,
		mouth_type: 0,
		eyebrow_type: 0,
		accessories_type: 0,
		hat_color: 0,
		clothe_type: 0,
		clothe_color: 0,
		clothe_graphic_type: 0
	});

	const data_keys = Object.keys(data);
	let index = $state(0);
	let save_finished: undefined | boolean = $state(undefined);
	let finished = $state(false);

	const get_image_url = (input_data) => {
		return `/api/v1/avatar/custom?${new URLSearchParams(input_data).toString()}`;
	};

	let image_url = $derived(get_image_url(data));

	const save_avatar = async () => {
		save_finished = false;
		const res = await fetch(`/api/v1/avatar/save?${new URLSearchParams(data).toString()}`, {
			method: 'POST'
		});
		if (res.ok) {
			save_finished = true;
		}
	};

	const finish = () => {
		save_finished = undefined;
		finished = true;
	};
</script>

<div class="page grid gap-8 lg:grid-cols-[20rem_1fr]">
	<div class="flex flex-col gap-4 lg:sticky lg:top-24 lg:self-start">
		<a href="/account/settings" class="link">{$t('words.settings')}</a>
		<div class="card grid place-items-center">
			<img src={image_url} alt="Avatar" class="h-40 w-40 lg:h-64 lg:w-64" />
		</div>
		<button type="button" onclick={finish} class="btn btn-primary btn-lg">{$t('words.finish')}</button>
	</div>

	<div class="flex min-w-0 flex-col gap-5">
		<div class="flex items-center gap-3">
			<div class="flex-1">
				<h1 class="page-title">{translation_map[data_keys[index]]}</h1>
				<p class="text-secondary">{index + 1} / {data_keys.length}</p>
			</div>
			<button type="button" class="btn btn-secondary" disabled={index < 1} onclick={() => (index -= 1)}>
				{$t('words.back')}
			</button>
			<button
				type="button"
				class="btn btn-secondary"
				disabled={index >= data_keys.length - 1}
				onclick={() => (index += 1)}>{$t('words.next')}</button
			>
		</div>
		<div class="bg-surface-2 h-2 overflow-hidden rounded-full">
			<div
				class="bg-primary h-full rounded-full transition-all"
				style="width: {((index + 1) / data_keys.length) * 100}%"
			></div>
		</div>
		<div class="grid grid-cols-3 gap-3 sm:grid-cols-4 xl:grid-cols-5">
			{#each Array.from(Array(item_count[data_keys[index]]).keys()) as key}
				<button
					type="button"
					aria-pressed={data[data_keys[index]] === key}
					class="bg-surface hover:bg-surface-2 rounded-2xl border-2 p-2 transition {data[
						data_keys[index]
					] === key
						? 'border-[var(--link)]'
						: 'border-base'}"
					onclick={() => {
						data[data_keys[index]] = key;
						if (index < data_keys.length - 1) {
							index++;
						} else {
							finish();
						}
					}}
				>
					<img
						src={get_image_url({ ...data, [data_keys[index]]: key })}
						in:fade|global={{ duration: 100 }}
						alt="Option {key + 1}"
						class="w-full"
					/>
				</button>
			{/each}
		</div>
	</div>
</div>

{#if finished}
	<div class="modal-backdrop" transition:fade|global={{ duration: 200 }}>
		<div class="modal flex max-w-md flex-col items-center gap-5 text-center" role="dialog" aria-modal="true">
			<h1 class="text-3xl font-extrabold">{$t('avatar_settings.thats_you')}</h1>
			<img class="h-56 w-56" src={get_image_url(data)} alt="Avatar" />
			<div class="grid w-full grid-cols-2 gap-2.5">
				<button
					class="btn btn-secondary"
					onclick={() => {
						index = 0;
						finished = false;
					}}>{$t('avatar_settings.start_over')}</button
				>
				<button class="btn btn-secondary" onclick={() => (finished = false)}>{$t('words.back')}</button>
				{#if save_finished === true}
					<a href="/account/settings" class="btn btn-primary col-span-2">
						✓ {$t('avatar_settings.go_back')}
					</a>
				{:else}
					<button
						class="btn btn-primary btn-lg col-span-2"
						disabled={save_finished === false}
						onclick={save_avatar}
					>
						{#if save_finished === false}<Spinner my_20={false} />{:else}{$t('words.save')}{/if}
					</button>
				{/if}
			</div>
		</div>
	</div>
{/if}
