"""Run: python -m streamlit run app.py"""
from datetime import date, timedelta
import pandas as pd
import streamlit as st
from ai_planner import plan_recipe
from inventory import add_food, init_db, list_food, urgency, record_cooking, summary, validate_usage

st.set_page_config(page_title='Food Rescue AI', page_icon='🥕', layout='wide')
init_db()
st.title('🥕 Food Rescue AI')
st.caption('Save ingredients • Plan a meal • Measure what you used')
st.warning('Learning prototype. Use demo/non-sensitive data. AI cannot determine food safety. Never use spoiled food; follow food-safety guidance and ask a responsible adult or professional when unsure.')

with st.sidebar:
    st.header('How it works')
    st.write('1. Record an ingredient in grams and its use-by date.\n\n2. Generate a Gemini recipe.\n\n3. Review the ingredients.\n\n4. Log a meal only after cooking it.')
    st.info('All amounts are in grams in this beginner version. The database stays on your computer; inventory details sent to Gemini are processed via its API.')

add_tab, planner_tab, impact_tab = st.tabs(['🥦 Inventory', '🍲 AI Meal Planner', '📊 Tracked Impact'])

with add_tab:
    st.subheader('Add an ingredient')
    with st.form('add_ingredient', clear_on_submit=True):
        name = st.text_input('Food name', placeholder='Example: tomato')
        grams = st.number_input('Quantity (grams)', min_value=1, max_value=100000, value=300, step=50)
        use_by = st.date_input('Date on package / planned use-by', value=date.today()+timedelta(days=2))
        submitted = st.form_submit_button('Add to inventory', type='primary')
    if submitted:
        try:
            add_food(name, int(grams), use_by)
            st.success('Ingredient added to local inventory!')
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    items = list_food()
    if items:
        table = pd.DataFrame([{**x, 'urgency': urgency(x['use_by'])} for x in items])
        st.dataframe(table, use_container_width=True, hide_index=True)
    else:
        st.info('Inventory is empty. Add an ingredient above.')

with planner_tab:
    st.subheader('Plan a meal with ingredients on hand')
    dietary_note = st.text_input('Dietary preference (optional)', placeholder='Example: vegetarian; no peanuts')
    if st.button('✨ Ask Gemini for one recipe', type='primary'):
        try:
            with st.spinner('Planning from current inventory...'):
                st.session_state['recipe'] = plan_recipe(list_food(), dietary_note)
            st.success('Recipe generated. Review it before cooking.')
        except Exception as exc:
            st.session_state.pop('recipe', None)
            st.error(f'Could not generate a valid plan: {exc}')

    if 'recipe' in st.session_state:
        recipe = st.session_state['recipe']
        st.markdown(f'### {recipe.recipe_name}')
        st.write(recipe.why_this_recipe)
        st.write(f'**Approximate time:** {recipe.minutes} minutes')
        current = {x['id']: x for x in list_food()}
        st.write('**Ingredients from inventory:**')
        for use in recipe.uses:
            label = current.get(use.item_id, {}).get('name', f'Item #{use.item_id}')
            st.write(f'- {label}: {use.grams} g')
        if recipe.optional_pantry_items:
            st.write('**Optional extras:** ' + ', '.join(recipe.optional_pantry_items))
        st.write('**Cooking steps:**')
        for n, step in enumerate(recipe.steps, start=1):
            st.write(f'{n}. {step}')
        st.info('**AI safety note:** ' + recipe.safety_note)
        st.warning('Only record the meal if you actually cooked it with these quantities. Recipe may be outdated if the inventory has changed.')
        if st.button('✅ I cooked this — record ingredients used'):
            try:
                # Recheck real inventory right before deducting stock.
                validate_usage(recipe.uses, list_food())
                amount = record_cooking(recipe.recipe_name, recipe.uses)
                del st.session_state['recipe']
                st.success(f'Cooking recorded: {amount} grams consumed from inventory.')
                st.rerun()
            except ValueError as exc:
                st.error('Could not save: ' + str(exc))

with impact_tab:
    data = summary()
    c1, c2 = st.columns(2)
    c1.metric('Grams recorded as used', data['tracked_grams_used'])
    c2.metric('Meals logged', data['meals_logged'])
    st.caption('This is an ingredient-use metric, NOT verified food waste prevented or environmental impact.')
    items = list_food()
    if items:
        df = pd.DataFrame(items)
        st.subheader('Current quantity by ingredient')
        st.bar_chart(df.groupby('name')['grams'].sum())
