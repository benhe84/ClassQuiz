<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	let color_map = {
		r: 'red',
		g: 'green',
		y: 'yellow',
		b: 'blue'
	};
	interface Props {
		code: string;
	}

	let { code }: Props = $props();
</script>

<div class="flex items-end justify-center gap-2">
	{#each code as c}
		<div class="flex flex-col items-center gap-1">
			<span
				class="border-field w-9 rounded-lg border"
				style="background-color: {color_map[c.toLowerCase()]}; height: {c.toLowerCase() == c
					? '2.25'
					: '4.5'}rem"
			></span>
			<span class="font-bold">{c}</span>
		</div>
	{/each}
</div>
