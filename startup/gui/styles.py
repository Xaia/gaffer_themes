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

if "style" not in preferences["ui"] :
	preferences["ui"]["style"] = Gaffer.StringPlug( defaultValue = "classic" )

Gaffer.Metadata.registerValue( preferences["ui"], "plugValueWidget:type", "GafferUI.LayoutPlugValueWidget", persistent = False )
Gaffer.Metadata.registerValue( preferences["ui"], "layout:section", "UI", persistent = False )

Gaffer.Metadata.registerValue(
	Gaffer.Preferences, "ui.style", "description",
	"""
	Selects the UI style. Changes take effect immediately across open windows.
	Can be overridden at startup with the `GAFFER_UI_STYLE` environment variable.
	""",
)
Gaffer.Metadata.registerValue( Gaffer.Preferences, "ui.style", "plugValueWidget:type", "GafferUI.PresetsPlugValueWidget" )
Gaffer.Metadata.registerValue( Gaffer.Preferences, "ui.style", "presetsPlugValueWidget:allowCustom", False )
Gaffer.Metadata.registerValue(
	Gaffer.Preferences, "ui.style", "presetNames",
	lambda plug : IECore.StringVectorData( GafferUI.Style.registeredStyleLabels() ),
)
Gaffer.Metadata.registerValue(
	Gaffer.Preferences, "ui.style", "presetValues",
	lambda plug : IECore.StringVectorData( GafferUI.Style.registeredStyles() ),
)

from PySide6 import QtCore

__pendingStyleName = None

def __applyPendingStyle() :

	global __pendingStyleName
	name = __pendingStyleName
	__pendingStyleName = None
	if name is not None :
		GafferUI.Style.applyStyle( name = name, applicationRoot = application.root() )

def __stylePlugSet( plug ) :

	global __pendingStyleName
	if plug.isSame( preferences["ui"]["style"] ) :
		# Only switch live once the UI event loop / initial style has been established.
		if len( application.root()["scripts"] ) :
			# Defer to next event-loop tick so the Preferences dropdown QMenu
			# finishes closing before top-level window stylesheets are swapped.
			__pendingStyleName = plug.getValue()
			QtCore.QTimer.singleShot( 0, __applyPendingStyle )

preferences.plugSetSignal().connect( __stylePlugSet )
