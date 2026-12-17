<script>
  /** kind: 'real' | 'sim' | 'mixed' */
  export let kind = 'real';
  const label = { real: 'Real data', sim: 'Simulated data', mixed: 'Real sales + simulated cost' };
</script>

<span class="tag {kind}">{label[kind] ?? kind}</span>

<style>
  .tag {
    display: inline-block;
    padding: 0.1rem 0.55rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    border: 1px solid;
    margin-right: 0.35rem;
  }
  .real { color: #1d6b43; background: #e6f4ec; border-color: #a9d7bd; }
  .sim { color: #8a4b00; background: #fff1de; border-color: #f0c48a; background-image: repeating-linear-gradient(135deg, transparent 0 5px, rgba(224,138,44,0.18) 5px 7px); }
  .mixed { color: #4a3d8a; background: #eeebfa; border-color: #c5bde8; }
</style>
