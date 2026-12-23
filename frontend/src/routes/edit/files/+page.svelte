<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { PageData } from './$types';
	import { fade } from 'svelte/transition';
	// import MediaComponent from '$lib/editor/MediaComponent.svelte';
	import { onMount } from 'svelte';
	import Uploader from './uploader.svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
	let edit_popup = $state(null);
	const images = data.images;
	const used_percent = Math.min(
		100,
		Math.round((data.storage_usage.used / data.storage_usage.limit) * 100)
	);

	const close_popup_handler = (e: Event) => {
		if (e.target !== e.currentTarget) return;
		edit_popup = null;
	};
	onMount(() => {
		window.onkeydown = (e: KeyboardEvent) => {
			if (e.key === 'Escape') {
				edit_popup = null;
			}
		};
	});

	const save_image_metadata = async (e: Event) => {
		e.preventDefault();
		await fetch(`/api/v1/storage/meta/${edit_popup.id}`, {
			method: 'PUT',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({ filename: edit_popup.filename, alt_text: edit_popup.alt_text })
		});
		edit_popup = null;
		window.location.reload();
	};

	const delete_image = async (id: string) => {
		if (!confirm($t('design.confirm_file'))) return;
		await fetch(`/api/v1/storage/meta/${id}`, { method: 'DELETE' });
		window.location.reload();
	};
</script>

<div class="page flex flex-col gap-7">
	<div class="flex flex-col gap-3">
		<h1 class="page-title">{$t('words.files_library')}</h1>
		<p class="text-secondary">
			{$t('file_dashboard.storage_usage', {
				used: (data.storage_usage.used / (1024 * 1024)).toFixed(2),
				total: (data.storage_usage.limit / (1024 * 1024)).toFixed(0),
				percent: used_percent
			})}
		</p>
		<div class="bg-surface-2 h-2.5 max-w-md overflow-hidden rounded-full">
			<div class="bg-primary h-full rounded-full" style="width: {used_percent}%"></div>
		</div>
	</div>
	<Uploader />
	<div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
		{#each images as image}
			{@const unused = image.quiztivities.length === 0 && image.quizzes.length === 0}
			<article class="card flex flex-col overflow-hidden p-0">
				{#if image.mime_type?.startsWith('video/')}
					<video
						src="/api/v1/storage/download/{image.id}"
						class="bg-surface-2 h-44 w-full object-contain"
						preload="metadata"
						controls
						muted
					></video>
				{:else}
				<img
					src="/api/v1/storage/download/{image.id}"
					class="bg-surface-2 h-44 w-full object-contain"
					loading="lazy"
					alt={image.alt_text || $t('file_dashboard.not_available')}
				/>
				{/if}
				<div class="flex flex-1 flex-col gap-1 p-5">
					<h2 class="truncate font-sans text-lg font-bold tracking-normal">
						{image.filename ?? $t('file_dashboard.missing')}
					</h2>
					<p class="text-secondary">
						{$t('file_dashboard.caption', {
							caption: image.alt_text ?? $t('file_dashboard.missing')
						})}
					</p>
					<p class="text-muted text-[0.9375rem]">
						{(image.size / (1024 * 1024)).toFixed(2)} MB,
						{new Date(image.uploaded_at).toLocaleDateString()}
					</p>
					<div class="mt-auto flex flex-wrap gap-2 pt-4">
						<button
							class="btn btn-soft flex-1"
							onclick={() => {
								edit_popup = image;
							}}>{$t('file_dashboard.edit_details')}</button
						>
						{#if unused}
							<button class="btn btn-danger" onclick={() => delete_image(image.id)}>
								{$t('words.delete')}
							</button>
						{/if}
					</div>
				</div>
			</article>
		{/each}
	</div>
</div>

{#if edit_popup}
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="modal-backdrop" transition:fade={{ duration: 100 }} onclick={close_popup_handler}>
		<form class="modal flex flex-col gap-5" onsubmit={save_image_metadata}>
			<h1 class="text-2xl font-bold">{$t('file_dashboard.edit_the_image')}</h1>
			<div>
				<label for="name" class="label">{$t('file_dashboard.filename_word')}</label>
				<input class="input" id="name" type="text" bind:value={edit_popup.filename} />
			</div>
			<div>
				<label for="alt_text" class="label">{$t('file_dashboard.alt_text')}</label>
				<input class="input" id="alt_text" type="text" bind:value={edit_popup.alt_text} />
			</div>
			<div class="flex justify-end gap-2.5">
				<button type="button" class="btn btn-secondary" onclick={() => (edit_popup = null)}>
					{$t('words.close')}
				</button>
				<button type="submit" class="btn btn-primary">{$t('words.save')}</button>
			</div>
		</form>
	</div>
{/if}
