<script>
  export let kicker = '';
  export let tags = [];
</script>

<div class="ph">
  {#if kicker}<div class="kicker">{kicker}</div>{/if}
  <div class="tags">
    {#each tags as t}
      <span class="tag {t}">{t === 'real' ? 'REAL DATA' : t === 'sim' ? 'SIMULATED' : 'REAL SALES + SIMULATED COST'}</span>
    {/each}
  </div>
</div>

<style>
  .ph { margin: 0 0 0.5rem 0; }
  .kicker { font-size: 0.85rem; color: var(--grey-600, #57606a); margin-bottom: 0.4rem; }
  .tags { display: flex; gap: 0.4rem; flex-wrap: wrap; }
  .tag { padding: 0.12rem 0.6rem; border-radius: 999px; font-size: 0.7rem; font-weight: 700; letter-spacing: 0.04em; border: 1px solid; }
  .real { color: #1d6b43; background: #e6f4ec; border-color: #a9d7bd; }
  .sim { color: #8a4b00; background-color: #fff1de; border-color: #f0c48a;
         background-image: repeating-linear-gradient(135deg, transparent 0 5px, rgba(224,138,44,0.2) 5px 7px); }
  .mixed { color: #4a3d8a; background: #eeebfa; border-color: #c5bde8; }
</style>
