drop event trigger if exists ensure_rls;
drop function if exists rls_auto_enable();
drop view if exists course_topics_view;
drop table if exists generated_content, study_plan_topics, study_plans, chunks, topics, documents cascade;
drop function if exists match_chunks(vector, text, float, int, text, text, text);
drop function if exists match_chunks(vector, text, float, int, text, text, text, text);
drop function if exists reset_eval_tables();
drop type if exists course, content_type, language cascade;