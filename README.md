<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/header-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="assets/header-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="Emirhan Emre. Data engineer. PostgreSQL, data modelling, pipelines." src="assets/header-light.svg" width="100%">
</picture>

I'm Emirhan, a data engineer and fourth-year Information Systems Engineering student at Sakarya University, Türkiye. I design relational models, put business rules where the data lives, and build the SQL that turns raw events into numbers people act on.

Find me on [LinkedIn](https://www.linkedin.com/in/emirhan-emre-7a103529b).

## Geri Kazan: the database behind municipal waste collection

**Data Engineering Lead** · PostgreSQL 17, NestJS, Docker

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/schema-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="assets/schema-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/schema-dark.svg">
  <img alt="97 tables, 271 foreign keys, 573 check constraints, 253 functions, 394 indexes and 18 migrations" src="assets/schema-light.svg" width="100%">
</picture>

A pickup request moves through verification, vehicle assignment, collection and expert inspection, and ends in a reward or a penalty. I lead the data architecture that keeps every step consistent.

- **Safe retries:** an idempotency table means a repeated mobile request is processed once.
- **Reliable events:** changes and their outgoing events are saved together through an outbox table.
- **Concurrent writes:** row and advisory locks protect capacity and status changes.
- **Schema evolution:** 18 versioned migrations build the whole database from empty.

The project was selected for and presented at COP31 in Türkiye. *Private repository.*

## MOS'SO: from shopper events to customer segments

**Data architecture and development** · PostgreSQL, SQL, Node.js

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/lineage-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="assets/lineage-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/lineage-dark.svg">
  <img alt="Analytics lineage: events to daily_product_stats to product demand; order_lines to sales_lines to margin and profit; customer_stats to customer_segments to campaign targeting" src="assets/lineage-light.svg" width="100%">
</picture>

A job runs every 15 minutes and rebuilds the last three days, so late events are counted and a rerun never doubles a number. Customers are scored on recency, frequency and spend, then placed in segments such as VIP, loyal, at risk and dormant.

<details>
<summary>See the rollup in SQL</summary>

```sql
insert into daily_product_stats (day, product_id, views, viewers, carts)
select (at at time zone 'Europe/Istanbul')::date,
       product_id,
       count(*)                   filter (where type = 'view'),
       count(distinct visitor_id) filter (where type = 'view'),
       count(*)                   filter (where type = 'cart')
from events
where product_id is not null
  and at >= ((now() at time zone 'Europe/Istanbul')::date - $1::int)::timestamp
            at time zone 'Europe/Istanbul'
group by 1, 2
on conflict (day, product_id) do update
  set views   = excluded.views,
      viewers = excluded.viewers,
      carts   = excluded.carts;
```

Shortened from the real query, which tracks four more measures.

</details>

The store has not launched yet, so it runs on sample data. [Open the storefront preview](https://emirhanemre00.github.io/mosso_preview/)

## SERA: training data at scale

**Graduation project, model lead** · Python, PyTorch, CLIP, SigLIP

SERA helps visually impaired people check whether their clothes match. I compared four visual backbones on the same 100,000 outfits, then trained the selected setup on 623,680. *Private repository.*

## More data work

- **AquaCircle** compares water, energy and lifecycle cost for industrial cooling, and stores the inputs behind every result so it can be traced. Python, FastAPI, SciPy. *Private repository.*
- **[DevHub](https://github.com/GDG-on-Campus-Sakarya/DevHub)** helps students find projects and teammates. I work on its data rules and database security in Firebase.
- **[EHA](https://github.com/aliHimeyda/EHA)** rebuilds a 3D head from phone photos. I wrote the reconstruction module in Python and PyTorch.
- **SPS Group**, data management internship, summer 2025: product master data, bills of materials and production routes in SAP ERP.

## Stack

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/stack-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="assets/stack-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img alt="PostgreSQL, Python, Docker, Git, GitHub Actions, Linux, FastAPI, NestJS, TypeScript, PyTorch, Supabase and Firebase" src="assets/stack-light.svg" width="100%">
</picture>

**Learning now:** orchestration, warehousing and streaming, through the DataTalks.Club Data Engineering Zoomcamp (2027 cohort).

## Activity

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/activity-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="assets/activity-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
  <img alt="Calendar of my GitHub contributions over the last year" src="assets/activity-light.svg" width="100%">
</picture>

## Community

- Data Engineer on the core team at **Google Developer Groups on Campus Sakarya**
- President of my university's **Digital Games and Esports Society** for two years
