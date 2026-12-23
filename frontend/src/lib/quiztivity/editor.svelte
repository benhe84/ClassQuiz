<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Data } from './types';
	import { getLocalization } from '$lib/i18n';
	import AddNewSlide from './add_new_slide.svelte';
	import { QuizTivityTypes } from './types';
	import PdfEdit from './components/pdf/edit.svelte';
	import MemoryEdit from './components/memory/edit.svelte';
	import MarkdownEdit from './components/markdown/edit.svelte';
	import AbcdEdit from './components/abcd/edit.svelte';
	import { flip } from 'svelte/animate';
	import { createEventDispatcher } from 'svelte';
	import SharesPopover from '$lib/quiztivity/shares_popover.svelte';

	const { t } = getLocalization();
	const type_names = {
		MEMORY: 'Memory',
		MARKDOWN: 'Text',
		ABCD: $t('words.multiple_choice')
	};
	const dispatch = createEventDispatcher();

	interface Props {
		data: Data;
		saving: boolean;
	}

	let { data = $bindable(), saving }: Props = $props();

	let selected_slide = $state(null);
	let opened_slide = $state(null);
	let selected_type = $state(undefined);
	let shares_menu_open = $state(false);

	for (let i = 0; i < data.pages.length; i++) {
		const id = (Math.random() + 1).toString(36).substring(7);
		const type: QuizTivityTypes = data.pages[i].type as QuizTivityTypes;
		data.pages[i] = { ...data.pages[i], id, type };
	}
	const handle_slide_add = (type: QuizTivityTypes | undefined | null) => {
		if (!type) {
			return;
		}
		const id = (Math.random() + 1).toString(36).substring(7);
		data.pages.push({ title: undefined, data: undefined, type, id });
		opened_slide = data.pages.length - 1;
	};
	$effect(() => {
		handle_slide_add(selected_type);
	});

	const delete_slide = () => {
		console.log(selected_slide);
		data.pages.splice(selected_slide, 1);
		data.pages = data.pages;
		selected_slide = null;
	};

	const arraymove = (arr: any[], fromI: number, toI: number) => {
		const el = arr[fromI];
		arr.splice(fromI, 1);
		arr.splice(toI, 0, el);
	};
	const move_slide_left = () => {
		arraymove(data.pages, selected_slide, selected_slide - 1);
		selected_slide -= 1;
		data.pages = data.pages;
	};

	const move_slide_right = () => {
		arraymove(data.pages, selected_slide, selected_slide + 1);
		selected_slide += 1;
		data.pages = data.pages;
	};
</script>

{#if opened_slide === null}
	<div class="page flex flex-col gap-7">
		<div class="flex flex-wrap items-end gap-3">
			<div class="min-w-0 flex-1 basis-72">
				<label class="label" for="qt_title">Quiztivity</label>
				<input
					id="qt_title"
					class="input text-xl font-bold"
					placeholder={$t('quiztivity.editor.title_placeholder')}
					bind:value={data.title}
				/>
			</div>
			{#if data.id}
				<button type="button" class="btn btn-secondary min-h-12" onclick={() => (shares_menu_open = true)}>
					{$t('quiztivity.editor.open_shares_menu')}
				</button>
			{/if}
			<button
				type="button"
				class="btn btn-primary min-h-12"
				disabled={!data.title || saving}
				onclick={() => dispatch('save')}>{$t('words.save')}</button
			>
		</div>

		<ol class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
			{#each data.pages as page, i (page.id)}
				<li class="card flex flex-col gap-4 p-5" animate:flip={{ duration: 200 }}>
					<div>
						<p class="text-muted">{$t('design.page')} {i + 1}</p>
						<p class="text-xl font-bold">{type_names[page.type] ?? page.type}</p>
					</div>
					<div class="mt-auto flex items-center gap-1">
						<button type="button" class="btn btn-soft flex-1" onclick={() => (opened_slide = i)}>
							{$t('words.edit')}
						</button>
						<button
							type="button"
							class="icon-btn"
							aria-label={$t('quiztivity.editor.move_left')}
							title={$t('quiztivity.editor.move_left')}
							disabled={i === 0}
							onclick={() => {
								selected_slide = i;
								move_slide_left();
							}}><svg class="h-5 w-5 -rotate-90" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button
						>
						<button
							type="button"
							class="icon-btn"
							aria-label={$t('quiztivity.editor.move_right')}
							title={$t('quiztivity.editor.move_right')}
							disabled={i === data.pages.length - 1}
							onclick={() => {
								selected_slide = i;
								move_slide_right();
							}}><svg class="h-5 w-5 rotate-90" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button
						>
						<button
							type="button"
							class="icon-btn"
							aria-label={$t('quiztivity.editor.delete')}
							title={$t('quiztivity.editor.delete')}
							onclick={() => {
								selected_slide = i;
								delete_slide();
							}}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button
						>
					</div>
				</li>
			{/each}
			<li>
				<button
					type="button"
					class="border-field text-primary hover:bg-surface-2 h-full min-h-36 w-full rounded-[1.125rem] border-2 border-dashed font-bold transition"
					onclick={() => {
						selected_type = null;
					}}>+ {$t('quiztivity.editor.add_new')}</button
				>
			</li>
		</ol>
	</div>
{:else}
	{@const sel_t = data.pages[opened_slide].type}
	<div class="page flex flex-col gap-6">
		<button type="button" class="btn btn-secondary self-start" onclick={() => (opened_slide = null)}>
			{$t('words.back')}
		</button>
		{#if sel_t === QuizTivityTypes.PDF}
			<PdfEdit />
		{:else if sel_t === QuizTivityTypes.MEMORY}
			<MemoryEdit bind:data={data.pages[opened_slide].data} />
		{:else if sel_t === QuizTivityTypes.MARKDOWN}
			<MarkdownEdit bind:data={data.pages[opened_slide].data} />
		{:else if sel_t === QuizTivityTypes.ABCD}
			<AbcdEdit bind:data={data.pages[opened_slide].data} />
		{:else}
			<h1 class="text-8xl">ERROR!</h1>
		{/if}
	</div>
{/if}

{#if selected_type === null}
	<AddNewSlide bind:type={selected_type} />
{/if}
{#if shares_menu_open}
	<SharesPopover id={data.id} bind:open={shares_menu_open} />
{/if}
