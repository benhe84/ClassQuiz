<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { onDestroy, onMount } from 'svelte';
	import Editor from '$lib/editor.svelte';
	import { footerVisible, navbarVisible } from '$lib/stores.svelte.ts';
	import type { Question } from '$lib/quiz_types';
	import { page } from '$app/state';
	navbarVisible.visible = false;
	footerVisible.visible = false;
	onDestroy(() => {
		navbarVisible.visible = true;
		footerVisible.visible = true;
	});
	interface Data {
		public: boolean;
		title: string;
		description: string;
		questions: Question[];
	}
	let data: Data = $state();
	let quiz_id = $state(null);
	onMount(() => {
		const from_localstorage = localStorage.getItem('create_game');
		if (from_localstorage === null) {
			let title = page.url.searchParams.get('title');
			title ??= '';
			data = { description: '', public: false, title, questions: [] };
		} else {
			data = JSON.parse(from_localstorage);
		}
	});
</script>

<svelte:head>
	<title>ClassQuiz - Create</title>
</svelte:head>

{#if data !== undefined}
	<Editor bind:data bind:quiz_id />
{/if}

