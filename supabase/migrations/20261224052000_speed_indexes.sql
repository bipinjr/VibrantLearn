-- Two indexes for queries that read far more rows than they return.

-- The student app's layout reads the newest assistant replies on every page. The new index hands
-- them over already in order, and covers everything messages_user_idx did, so that one goes: the
-- number of indexes to update on each message stays the same.
create index messages_user_created_idx on public.messages (user_id, created_at desc);
drop index public.messages_user_idx;

-- "Tonight's demand" looks for every plan due in the next 7 days, across all students.
create index study_plans_deadline_idx on public.study_plans (deadline_at);
