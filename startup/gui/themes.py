##########################################################################
#
#  Copyright (c) 2026, Gaffer Contributors. All rights reserved.
#
#  Redistribution and use in source and binary forms, with or without
#  modification, are permitted provided that the following conditions are
#  met:
#
#      * Redistributions of source code must retain the above
#        copyright notice, this list of conditions and the following
#        disclaimer.
#
#      * Redistributions in binary form must reproduce the above
#        copyright notice, this list of conditions and the following
#        disclaimer in the documentation and/or other materials provided with
#        the distribution.
#
#      * Neither the name of John Haddon nor the names of
#        any other contributors to this software may be used to endorse or
#        promote products derived from this software without specific prior
#        written permission.
#
#  THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS
#  IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
#  THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
#  PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
#  CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
#  EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
#  PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
#  PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
#  LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
#  NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
#  SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#
##########################################################################

import IECore
import Gaffer
import GafferUI

preferences = application.root()["preferences"]

if "ui" not in preferences :
	preferences["ui"] = Gaffer.Plug()

if "theme" not in preferences["ui"] :
	preferences["ui"]["theme"] = Gaffer.StringPlug( defaultValue = "default" )

Gaffer.Metadata.registerValue( preferences["ui"], "plugValueWidget:type", "GafferUI.LayoutPlugValueWidget", persistent = False )
Gaffer.Metadata.registerValue( preferences["ui"], "layout:section", "UI", persistent = False )

Gaffer.Metadata.registerValue(
	Gaffer.Preferences, "ui.theme", "description",
	"""
	Selects the UI theme applied at startup. Changes take effect after
	restarting Gaffer. Can be overridden with the `GAFFER_UI_THEME`
	environment variable.
	""",
)
Gaffer.Metadata.registerValue( Gaffer.Preferences, "ui.theme", "plugValueWidget:type", "GafferUI.PresetsPlugValueWidget" )
Gaffer.Metadata.registerValue( Gaffer.Preferences, "ui.theme", "presetsPlugValueWidget:allowCustom", False )
Gaffer.Metadata.registerValue(
	Gaffer.Preferences, "ui.theme", "presetNames",
	lambda plug : IECore.StringVectorData( GafferUI.Themes.registeredLabels() ),
)
Gaffer.Metadata.registerValue(
	Gaffer.Preferences, "ui.theme", "presetValues",
	lambda plug : IECore.StringVectorData( GafferUI.Themes.registeredNames() ),
)
