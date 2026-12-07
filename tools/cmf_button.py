"""Finance for Community Mod Framework players whose sidebar is CMF's, not ours (no CMF patch, or a patch older
than this mod). CMF's com_gui_sidebar.gui defines its own information_panel_bar, and that copy wins, so our Finance
button and the Finance window inside our sidebar are both gone (Workshop reports, 2026-12-07).

So Finance also registers itself in CMF's sidebar list, as Morgenröte does (a scripted gui and a placeholder
ideology named after the flag, added to the global list custom_button_list_flag), and the Finance window has a
second home, a scripted widget, shown only when our own sidebar never appeared. CMF marks its open window in the GUI
variable com_open_window; the bridge below ties that to our spec_finance."""
import finance_icon
import market_tab

FLAG = "spec_finance_sgui"
OURS = "spec_bar_ours"  # GetVariableSystem: our sidebar (or the CMF patch's merge of it) was created
HELD = "spec_cmf_held"  # GetVariableSystem: Finance is open and com_open_window points at it
FIN, PICK = market_tab.FIN, market_tab.PICK
COM = "com_open_window"

# set by the sidebar that hosts Finance; the fallback hides while it is set
MARK = f"""		widget = {{
			size = {{ 0 0 }}
			state = {{
				name = _show
				trigger_on_create = yes
				on_finish = "[GetVariableSystem.Set('{OURS}', 'yes')]"
			}}
		}}
"""


def _when(cond, *acts):
	return ("\t\twidget = {\n\t\t\tstate = {\n\t\t\t\ttrigger_when = \"[" + cond + "]\"\n"
	        + "".join(f"\t\t\t\ton_finish = \"[{a}]\"\n" for a in acts) + "\t\t\t}\n\t\t}\n")


def host_gui(host_body):
	"""The shared host type, and the fallback root that uses it when CMF's sidebar replaced ours."""
	held, fin, ours = (f"GetVariableSystem.Exists('{v}')" for v in (HELD, FIN, OURS))
	is_ours = f"GetVariableSystem.HasValue('{COM}', '{FLAG}')"
	bridge = "".join((
		# CMF's Finance button was clicked: its buttons leave closing vanilla's panels and the ledger to each window
		_when(f"And({is_ours}, Not({held}))", "InformationPanelBar.ClosePanel", "MapListPanelManager.CloseCurrentPanel",
		      f"GetVariableSystem.SetIf('{FIN}', 'open', Not({fin}))", f"GetVariableSystem.Clear('{PICK}')"),
		# Finance opened, by either button or a shortcut: CMF's other windows close, its Finance button lights
		_when(f"And({fin}, Not({held}))", f"GetVariableSystem.Set('{COM}', '{FLAG}')", f"GetVariableSystem.Set('{HELD}', 'yes')"),
		# Finance closed: CMF's Finance button goes dark, then the bridge resets (two steps, so neither races)
		_when(f"And3({held}, Not({fin}), {is_ours})", f"GetVariableSystem.Clear('{COM}')"),
		_when(f"And3({held}, Not({fin}), Not({is_ours}))", f"GetVariableSystem.Clear('{HELD}')"),
		# a journal shortcut keeps the Financial Markets panel open under Finance for its map mode, but this host sits
		# below vanilla's panels, so here the panel closes (the map mode goes with it)
		_when(f"GetVariableSystem.HasValue('{FIN}', 'journal_map')", "InformationPanelBar.ClosePanel"),
		# another CMF window, or the ledger, took over: Finance closes (vanilla panels: the navigation guard)
		_when(f"And3({held}, Not({is_ours}), Or(GetVariableSystem.Exists('{COM}'), MapListPanelManager.IsVisible))",
		      f"GetVariableSystem.Clear('{FIN}')", f"GetVariableSystem.Clear('{PICK}')"),
	))
	return f"""types spec_finance_host_types {{
	# the Finance window, its popups and the guard that closes it for vanilla panels: in our sidebar, or below
	type spec_finance_host = widget {{
		size = {{ 100% 100% }}
{host_body}	}}
}}

widget = {{
	name = spec_finance_cmf_host
	layer = layer_ingame_menu  # under the HUD, so CMF's sidebar and the flag stay over the window (as Morgenröte's)
	size = {{ 100% 100% }}
	visible = "[And(Not({ours}), GetPlayer.IsValid)]"
	using = hud_visibility
{bridge}	spec_finance_host = {{}}
}}
"""


def build(write):
	write(f"common/scripted_guis/spec_cmf_sguis.txt", f"# CMF's sidebar button for Finance: it shows, enables and runs this\n{FLAG} = {{\n\tscope = country\n}}\n")
	write(f"common/ideologies/spec_cmf_ideology.txt", f"# CMF's sidebar takes a button's icon and label from the ideology named as its flag\n"
	      f"{FLAG} = {{\n\ticon = \"{finance_icon.PATH}\"\n\tshow_in_list = no\n\tpriority = 0\n\tcharacter_ideology = no\n}}\n")
	add = (f"\t\tif = {{\n\t\t\tlimit = {{\n\t\t\t\tNOT = {{\n\t\t\t\t\tis_target_in_global_variable_list = {{\n"
	       f"\t\t\t\t\t\tname = custom_button_list_flag\n\t\t\t\t\t\ttarget = flag:{FLAG}\n\t\t\t\t\t}}\n\t\t\t\t}}\n\t\t\t}}\n"
	       f"\t\t\tadd_to_global_variable_list = {{\n\t\t\t\tname = custom_button_list_flag\n\t\t\t\ttarget = flag:{FLAG}\n\t\t\t}}\n\t\t}}\n")
	write("common/on_actions/spec_cmf_on_actions.txt",
	      "# Finance in CMF's sidebar list: new games at once, older saves within a month\n"
	      "on_game_started = {\n\ton_actions = { spec_cmf_register }\n}\n"
	      "on_monthly_pulse = {\n\ton_actions = { spec_cmf_register }\n}\n"
	      f"spec_cmf_register = {{\n\teffect = {{\n{add}\t}}\n}}\n")
	write("gui/scripted_widgets/spec_scripted_widgets.txt", "gui/spec_finance_host.gui = spec_finance_cmf_host\n")


def loc():
	# the flag's own key must name itself: CMF reads the flag's name through localization (Scope.GetFlagName) and
	# looks up the scripted gui and ideology by what it gets. Never translate it
	return (f' {FLAG}: "{FLAG}"\n {FLAG}_desc: "$SPEC_FINANCE_BTN$"\n'
	        f' {FLAG}_tooltip: "$SPEC_FINANCE_BUTTON_TT$"\n')
