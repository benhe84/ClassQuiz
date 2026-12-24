<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { EditorData } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';
	import Spinner from '$lib/Spinner.svelte';
	import CategoryInput from '$lib/components/CategoryInput.svelte';
	import InlineEditor from '$lib/inline-editor.svelte';
	const { t } = getLocalization();

	let uppyOpen = $state(false);
	let bg_uppy_open = $state(false);

	interface Props {
		edit_id: string;
		data: EditorData;
	}
	let { edit_id = $bindable(), data = $bindable() }: Props = $props();
	let custom_bg_color = $state(Boolean(data.background_color));

	$effect(() => {
		data.background_color = custom_bg_color ? data.background_color : undefined;
	});
</script>

<div class="card mx-auto flex max-w-3xl flex-col gap-8 sm:p-8">
	<h1 class="text-3xl font-extrabold">{$t('design.quiz_settings')}</h1>

	<div>
		<span class="label">{$t('words.title')}</span>
		<InlineEditor label={$t('words.title')} bind:text={data.title} />
	</div>

	<div>
		<label class="label" for="desc-input">{$t('words.description')}</label>
		<textarea id="desc-input" bind:value={data.description} rows="3" class="input"></textarea>
	</div>

	<div>
		<label class="label" for="category-input">{$t('design.category')}</label>
		<CategoryInput id="category-input" bind:value={data.category} />
	</div>

	{#if !data.shared_with_me}
		<fieldset>
			<legend class="label">{$t('design.visibility')}</legend>
			<div class="grid gap-3 sm:grid-cols-2">
				{#each [{ value: false, name: $t('words.private'), hint: $t('design.private_hint') }, { value: true, name: $t('words.public'), hint: $t('design.public_hint') }] as option}
					<button
						type="button"
						aria-pressed={data.public === option.value}
						onclick={() => (data.public = option.value)}
						class="rounded-2xl border-2 p-4 text-left transition {data.public === option.value
							? 'bg-primary-soft border-[var(--link)]'
							: 'border-base hover:bg-surface-2'}"
					>
						<span class="block text-lg font-bold">{option.name}</span>
						<span class="text-secondary block text-[0.9375rem]">{option.hint}</span>
					</button>
				{/each}
			</div>
		</fieldset>
	{/if}

	<div>
		<span class="label">{$t('design.cover')}</span>
		{#if data.cover_image}
			<div class="flex flex-col items-start gap-3">
				<img
					src="/api/v1/storage/download/{data.cover_image}"
					alt={$t('design.cover')}
					class="max-h-56 rounded-xl object-contain"
				/>
				<button type="button" onclick={() => (data.cover_image = null)} class="btn btn-danger">
					{$t('design.remove_image')}
				</button>
			</div>
		{:else}
			{#await import('$lib/editor/uploader.svelte')}
				<Spinner my_20={false} />
			{:then c}
				<c.default bind:modalOpen={uppyOpen} {data} video_upload={false} />
			{/await}
		{/if}
	</div>

	<div>
		<label class="flex min-h-11 cursor-pointer items-center justify-between gap-4">
			<span class="font-bold">{$t('design.bg_color')}</span>
			<span class="switch" class:switch-on={custom_bg_color}
				><input type="checkbox" bind:checked={custom_bg_color} class="sr-only" /></span
			>
		</label>
		{#if custom_bg_color}
			<input
				type="color"
				bind:value={data.background_color}
				aria-label={$t('design.bg_color')}
				class="border-field mt-2 h-11 w-20 cursor-pointer rounded-xl border p-1"
			/>
		{/if}
	</div>

	<div>
		<span class="label">{$t('editor.bg_image')}</span>
		{#if data.background_image}
			<button
				type="button"
				onclick={() => (data.background_image = undefined)}
				class="btn btn-danger">{$t('design.remove_image')}</button
			>
		{:else}
			{#await import('$lib/editor/uploader.svelte')}
				<Spinner my_20={false} />
			{:then c}
				<c.default bind:modalOpen={bg_uppy_open} {data} selected_question={-1} video_upload={false} />
			{/await}
		{/if}
	</div>
</div>
