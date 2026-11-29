-- This Source Code Form is subject to the terms of the bCDDL, v. 1.1.
-- Speed Perception User Study: Live Speedometer + RPM Needle & Digital Speed Toggle
-- Press 'G' in-game to manually toggle gauges ON/OFF at any time.
-- Also listens on UDP 127.0.0.1:64257 for automatic "SHOW" / "HIDE" commands from user_study.py
-- (keeps gauges ON during Pre-Test 0.00-0.77 km, then automatically hides them at the Pre-Test boundary).

local M = {}
M.type = "auxiliary"

-- Default to visible (false) so gauges are ON during Preparation and Pre-Test
local gaugesHidden = false
local udpControlSocket = nil
local CONTROL_HOST = "127.0.0.1"
local CONTROL_PORT = 64257

local targetMeshes = {
  bastion_speedometer_needle = true,
  bastion_tachometer_needle = true
}

local function applyGaugeState()
  electrics.values.study_hide_gauges = gaugesHidden and 1 or 0
  if v and v.data and v.data.props then
    for _, prop in pairs(v.data.props) do
      if type(prop) == "table" and prop.mesh and targetMeshes[prop.mesh] then
        prop.hidden = gaugesHidden
      end
    end
  end
end

local function closeControlSocket()
  if udpControlSocket then
    pcall(function() udpControlSocket:close() end)
    udpControlSocket = nil
  end
end

local function initControlSocket()
  closeControlSocket()
  local sockLib = socket
  if not sockLib then
    local ok, mod = pcall(require, "socket")
    if ok then sockLib = mod end
  end
  if not sockLib or not sockLib.udp then
    return
  end
  local ok, s = pcall(sockLib.udp)
  if ok and s then
    local bound = pcall(function()
      s:setoption("reuseaddr", true)
      s:setsockname(CONTROL_HOST, CONTROL_PORT)
      s:settimeout(0)
    end)
    if bound then
      udpControlSocket = s
    else
      pcall(function() s:close() end)
    end
  end
end

local function pollControlSocket()
  if not udpControlSocket then return end
  for _ = 1, 8 do
    local msg = udpControlSocket:receive()
    if not msg then break end
    local cmd = string.upper((msg:gsub("^%s*(.-)%s*$", "%1")))
    if cmd == "HIDE" then
      gaugesHidden = true
    elseif cmd == "SHOW" then
      gaugesHidden = false
    elseif cmd == "TOGGLE" then
      gaugesHidden = not gaugesHidden
    end
  end
end

local function toggleGauges()
  gaugesHidden = not gaugesHidden
  applyGaugeState()
  if guihooks and guihooks.message then
    if gaugesHidden then
      guihooks.message("User Study Mode: Speedometer & RPM Gauges HIDDEN (Press G to show)", 4, "studyGaugeToggle")
    else
      guihooks.message("Preparation Mode: Speedometer & RPM Gauges VISIBLE (Press G to hide)", 4, "studyGaugeToggle")
    end
  end
end

local function setGaugesHidden(hidden)
  gaugesHidden = not not hidden
  applyGaugeState()
end

local function updateGFX(dt)
  pollControlSocket()
  applyGaugeState()
end

local function init(jbeamData)
  if jbeamData and jbeamData.startHidden ~= nil then
    gaugesHidden = jbeamData.startHidden
  else
    gaugesHidden = false
  end
  initControlSocket()
  applyGaugeState()
end

local function reset()
  applyGaugeState()
end

M.init = init
M.reset = reset
M.updateGFX = updateGFX
M.toggleGauges = toggleGauges
M.setGaugesHidden = setGaugesHidden

return M
