//////////////////////////////////////////////////////////////////////////
//
//  Copyright (c) 2011-2014, John Haddon. All rights reserved.
//  Copyright (c) 2012-2013, Image Engine Design Inc. All rights reserved.
//
//  Redistribution and use in source and binary forms, with or without
//  modification, are permitted provided that the following conditions are
//  met:
//
//      * Redistributions of source code must retain the above
//        copyright notice, this list of conditions and the following
//        disclaimer.
//
//      * Redistributions in binary form must reproduce the above
//        copyright notice, this list of conditions and the following
//        disclaimer in the documentation and/or other materials provided with
//        the distribution.
//
//      * Neither the name of John Haddon nor the names of
//        any other contributors to this software may be used to endorse or
//        promote products derived from this software without specific prior
//        written permission.
//
//  THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS
//  IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
//  THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
//  PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
//  CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
//  EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
//  PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
//  PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
//  LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
//  NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
//  SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
//
//////////////////////////////////////////////////////////////////////////

#include "GafferUI/StandardStyle.h"

#include "IECoreGL/Camera.h"
#include "IECoreGL/CurvesPrimitive.h"
#include "IECoreGL/Font.h"
#include "IECoreGL/FontLoader.h"
#include "IECoreGL/GL.h"
#include "IECoreGL/Group.h"
#include "IECoreGL/IECoreGL.h"
#include "IECoreGL/MeshPrimitive.h"
#include "IECoreGL/Selector.h"
#include "IECoreGL/Shader.h"
#include "IECoreGL/ShaderLoader.h"
#include "IECoreGL/ShaderStateComponent.h"
#include "IECoreGL/SpherePrimitive.h"
#include "IECoreGL/TextureLoader.h"
#include "IECoreGL/ToGLMeshConverter.h"
#include "IECoreGL/TypedStateComponent.h"

#include "IECoreScene/Font.h"
#include "IECoreScene/MeshPrimitive.h"

#include "Imath/ImathVecAlgo.h"
#include "Imath/ImathMatrixAlgo.h"

#include "boost/container/flat_map.hpp"
#include "boost/tokenizer.hpp"

using namespace GafferUI;
using namespace IECore;
using namespace IECoreScene;
using namespace IECoreGL;
using namespace Imath;
using namespace std;

//////////////////////////////////////////////////////////////////////////
// Internal utilities
//////////////////////////////////////////////////////////////////////////

namespace
{

const float g_endPointSize = 2.0f;

IECoreGL::GroupPtr line( const V3f &p0, const V3f &p1 )
{
	IntVectorDataPtr vertsPerCurve = new IntVectorData();
	vertsPerCurve->writable().push_back( 2 );
	IECoreGL::CurvesPrimitivePtr curves = new IECoreGL::CurvesPrimitive( CubicBasisf::linear(), IECoreScene::CurvesPrimitive::Wrap::NonPeriodic, vertsPerCurve );
	V3fVectorDataPtr verts = new V3fVectorData();
	verts->writable().push_back( p0 );
	verts->writable().push_back( p1 );
	curves->addPrimitiveVariable( "P", IECoreScene::PrimitiveVariable( IECoreScene::PrimitiveVariable::Vertex, verts ) );

	IECoreGL::GroupPtr result = new IECoreGL::Group();
	result->addChild( curves );
	result->getState()->add( new IECoreGL::CurvesPrimitive::UseGLLines( true ) );
	result->getState()->add( new IECoreGL::CurvesPrimitive::GLLineWidth( 2.0f ) );
	result->getState()->add( new IECoreGL::LineSmoothingStateComponent( true ) );

	return result;
}

IECoreGL::MeshPrimitivePtr cylinder( bool forSelection )
{
	static IECoreGL::MeshPrimitivePtr visualResult;
	static IECoreGL::MeshPrimitivePtr selectionResult;

	IECoreGL::MeshPrimitivePtr &result = forSelection ? selectionResult : visualResult;

	if( result )
	{
		return result;
	}

	/// \todo Move this bit to IECore::MeshPrimitive::createCyclinder().
	IECore::IntVectorDataPtr verticesPerFaceData = new IECore::IntVectorData;
	vector<int> &verticesPerFace = verticesPerFaceData->writable();

	IECore::IntVectorDataPtr vertexIdsData = new IECore::IntVectorData;
	vector<int> &vertexIds = vertexIdsData->writable();

	IECore::V3fVectorDataPtr pData = new IECore::V3fVectorData;
	vector<V3f> &p = pData->writable();

	const float height = 1.0f;
	const float radius = forSelection ? 0.1f : 0.03f;

	const int numDivisions = 30;
	for( int i = 0; i < numDivisions; ++i )
	{
		const float angle = 2 * M_PI * (float)i/(float)(numDivisions-1);

		p.push_back( V3f( radius * cos( angle ), 0, radius * sin( angle ) ) );
		p.push_back( V3f( radius * cos( angle ), height, radius * sin( angle ) ) );

		verticesPerFace.push_back( 4 );

		vertexIds.push_back( i * 2 );
		vertexIds.push_back( i * 2 + 1 );

		const int ii = i == numDivisions - 1 ? 0 : i + 1;

		vertexIds.push_back( ii * 2 + 1 );
		vertexIds.push_back( ii * 2 );
	}

	IECoreScene::MeshPrimitivePtr mesh = new IECoreScene::MeshPrimitive( verticesPerFaceData, vertexIdsData, "linear", pData );
	IECoreGL::ToGLMeshConverterPtr converter = new ToGLMeshConverter( mesh );
	result = runTimeCast<IECoreGL::MeshPrimitive>( converter->convert() );

	return result;
}

IECoreGL::MeshPrimitivePtr torus( bool forSelection )
{
	static IECoreGL::MeshPrimitivePtr visualResult;
	static IECoreGL::MeshPrimitivePtr selectionResult;

	IECoreGL::MeshPrimitivePtr &result = forSelection ? selectionResult : visualResult;

	/// \todo Move this bit to IECore::MeshPrimitive::createTorus().
	IECore::IntVectorDataPtr verticesPerFaceData = new IECore::IntVectorData;
	vector<int> &verticesPerFace = verticesPerFaceData->writable();

	IECore::IntVectorDataPtr vertexIdsData = new IECore::IntVectorData;
	vector<int> &vertexIds = vertexIdsData->writable();

	IECore::V3fVectorDataPtr pData = new IECore::V3fVectorData;
	vector<V3f> &p = pData->writable();

	const float radiusJ = forSelection ? 0.1 : 0.03;
	const float radiusI = 1 + radiusJ;

	const int numDivisionsI = 60;
	const int numDivisionsJ = 15;
	for( int i = 0; i < numDivisionsI; ++i )
	{
		const float iAngle = 2 * M_PI * (float)i/(float)(numDivisionsI-1);
		const V3f v( cos( iAngle ), 0, sin( iAngle ) );
		const V3f circleCenter = v * radiusI;

		const int ii = i == numDivisionsI - 1 ? 0 : i + 1;

		for( int j = 0; j < numDivisionsJ; ++j )
		{
			const float jAngle = 2 * M_PI * (float)j/(float)(numDivisionsJ-1);
			p.push_back(
				circleCenter + radiusJ * ( cos( jAngle ) * v + V3f( 0, sin( jAngle ), 0 ) )
			);

			const int jj = j == numDivisionsJ - 1 ? 0 : j + 1;

			verticesPerFace.push_back( 4 );

			vertexIds.push_back( i * numDivisionsJ + j );
			vertexIds.push_back( i * numDivisionsJ + jj );
			vertexIds.push_back( ii * numDivisionsJ + jj );
			vertexIds.push_back( ii * numDivisionsJ + j );
		}
	}

	IECoreScene::MeshPrimitivePtr mesh = new IECoreScene::MeshPrimitive( verticesPerFaceData, vertexIdsData, "linear", pData );
	IECoreGL::ToGLMeshConverterPtr converter = new ToGLMeshConverter( mesh );
	result = runTimeCast<IECoreGL::MeshPrimitive>( converter->convert() );

	return result;
}

IECoreGL::MeshPrimitivePtr cone()
{
	static IECoreGL::MeshPrimitivePtr result;
	if( result )
	{
		return result;
	}

	/// \todo Move this bit to IECore::MeshPrimitive::createCone().
	IECore::IntVectorDataPtr verticesPerFaceData = new IECore::IntVectorData;
	vector<int> &verticesPerFace = verticesPerFaceData->writable();

	IECore::IntVectorDataPtr vertexIdsData = new IECore::IntVectorData;
	vector<int> &vertexIds = vertexIdsData->writable();

	IECore::V3fVectorDataPtr pData = new IECore::V3fVectorData;
	vector<V3f> &p = pData->writable();

	const float height = 1.5f;
	const float radius = 0.5f;

	p.push_back( V3f( 0, height, 0 ) );

	const int numDivisions = 30;
	for( int i = 0; i < numDivisions; ++i )
	{
		const float angle = 2 * M_PI * (float)i/(float)(numDivisions-1);
		p.push_back( radius * V3f( cos( angle ), 0, sin( angle ) ) );
		verticesPerFace.push_back( 3 );
		vertexIds.push_back( 0 );
		vertexIds.push_back( i + 1 );
		vertexIds.push_back( i == numDivisions - 1 ? 1 : i + 2 );
	}

	IECoreScene::MeshPrimitivePtr mesh = new IECoreScene::MeshPrimitive( verticesPerFaceData, vertexIdsData, "linear", pData );
	IECoreGL::ToGLMeshConverterPtr converter = new ToGLMeshConverter( mesh );
	result = runTimeCast<IECoreGL::MeshPrimitive>( converter->convert() );

	return result;
}

IECoreGL::MeshPrimitivePtr cube()
{
	static IECoreGL::MeshPrimitivePtr result;
	if( result )
	{
		return result;
	}

	IECoreScene::MeshPrimitivePtr mesh = IECoreScene::MeshPrimitive::createBox(
		Box3f( V3f( -1 ), V3f( 1 ) )
	);

	IECoreGL::ToGLMeshConverterPtr converter = new ToGLMeshConverter( mesh );
	result = runTimeCast<IECoreGL::MeshPrimitive>( converter->convert() );

	return result;
}

using HandleMap = boost::container::flat_map<Style::Axes, IECoreGL::GroupPtr>;

IECoreGL::GroupPtr translateHandle( Style::Axes axes, bool forSelection )
{
	static HandleMap visualHandles;
	static HandleMap selectionHandles;

	HandleMap &handles = forSelection ? selectionHandles : visualHandles;

	if( handles[axes] )
	{
		return handles[axes];
	}

	IECoreGL::GroupPtr group = new IECoreGL::Group;
	group->getState()->add(
		new IECoreGL::ShaderStateComponent( ShaderLoader::defaultShaderLoader(), TextureLoader::defaultTextureLoader(), "", "", IECoreGL::Shader::constantFragmentSource(), new CompoundObject )
	);

	if( axes == Style::X || axes == Style::Y || axes == Style::Z )
	{
		IECoreGL::GroupPtr coneGroup = new IECoreGL::Group;
		coneGroup->addChild( cone() );
		coneGroup->setTransform( M44f().scale( V3f( 0.25 ) ) * M44f().translate( V3f( 0, 1, 0 ) ) );

		// Line ensures minimum width when very small on screen,
		// like the corner gnomon in the SceneView.
		group->addChild( line( V3f( 0 ), V3f( 0, 1, 0 ) ) );
		// Cylinder provides a chunkier handle for picking when
		// bigger on screen, like the TranslateHandle.
		group->addChild( cylinder( forSelection ) );
		group->addChild( coneGroup );

		if( axes == Style::X )
		{
			group->setTransform( M44f().rotate( V3f( 0, 0, -M_PI / 2.0f ) ) );
		}
		else if( axes == Style::Z )
		{
			group->setTransform( M44f().rotate( V3f( M_PI / 2.0f, 0, 0 ) ) );
		}
	}
	else if( axes == Style::XY || axes == Style::XZ || axes == Style::YZ )
	{
		IECoreGL::GroupPtr cubeGroup = new IECoreGL::Group;
		cubeGroup->setTransform( M44f().scale( V3f( 0.1, 0.1, 0.01 ) ) * M44f().translate( V3f( 0.5, 0.5, 0 ) ) );
		cubeGroup->addChild( cube() );
		group->addChild( cubeGroup );

		if( axes == Style::XZ )
		{
			group->setTransform( M44f().rotate( V3f( M_PI / 2.0f, 0, 0 ) ) );
		}
		else if( axes == Style::YZ )
		{
			group->setTransform( M44f().rotate( V3f( 0, -M_PI / 2.0f, 0 ) ) );
		}
	}
	else if( axes == Style::XYZ )
	{
		IECoreGL::GroupPtr cubeGroup = new IECoreGL::Group;
		cubeGroup->setTransform( M44f().scale( V3f( 0.1 ) ) );
		cubeGroup->addChild( cube() );
		group->addChild( cubeGroup );
	}

	handles[axes] = group;
	return group;
}

IECoreGL::GroupPtr rotateHandle( Style::Axes axes, bool forSelection )
{
	static HandleMap visualHandles;
	static HandleMap selectionHandles;

	HandleMap &handles = forSelection ? selectionHandles : visualHandles;

	if( handles[axes] )
	{
		return handles[axes];
	}

	IECoreGL::GroupPtr group = new IECoreGL::Group;
	if( axes == Style::X || axes == Style::Y || axes == Style::Z )
	{
		group->addChild( torus( forSelection ) );

		group->getState()->add(
			new IECoreGL::ShaderStateComponent( ShaderLoader::defaultShaderLoader(), TextureLoader::defaultTextureLoader(), "", "", IECoreGL::Shader::constantFragmentSource(), new CompoundObject )
		);

		if( axes == Style::X )
		{
			group->setTransform( M44f().rotate( V3f( 0, 0, -M_PI / 2.0f ) ) );
		}
		else if( axes == Style::Z )
		{
			group->setTransform( M44f().rotate( V3f( M_PI / 2.0f, 0, 0 ) ) );
		}
	}
	else if( axes == Style::XYZ )
	{
		group->addChild( new IECoreGL::SpherePrimitive() );
	}
	else
	{
		throw Exception( "Unsupported axes" );
	}

	handles[axes] = group;
	return group;
}

const IECoreGL::Group *rotateHandleXYZHighlight()
{
	static IECoreGL::GroupPtr group;
	if( group )
	{
		return group.get();
	}

	group = new IECoreGL::Group();
	group->addChild( new SpherePrimitive( 1.03f, 0.99 ) );
	group->getState()->add(
		new IECoreGL::ShaderStateComponent( ShaderLoader::defaultShaderLoader(), TextureLoader::defaultTextureLoader(), "", "", IECoreGL::Shader::constantFragmentSource(), new CompoundObject )
	);

	return group.get();
}

IECoreGL::GroupPtr scaleHandle( Style::Axes axes, bool forSelection )
{
	static HandleMap visualHandles;
	static HandleMap selectionHandles;

	HandleMap &handles = forSelection ? selectionHandles : visualHandles;

	IECoreGL::GroupPtr group;

	if( axes == Style::XY || axes == Style::XZ || axes == Style::YZ )
	{
		group = translateHandle( axes, forSelection );
	}
	else
	{
		IECoreGL::GroupPtr cubeGroup = new IECoreGL::Group;
		cubeGroup->addChild( cube() );
		cubeGroup->setTransform( M44f().scale( V3f( 0.1 ) ) * M44f().translate( V3f( 0, axes == Style::XYZ ? 0 : 1, 0 ) ) );

		group = new IECoreGL::Group;

		if( axes != Style::XYZ )
		{
			group->addChild( cylinder( forSelection ) );
		}
		group->addChild( cubeGroup );

		group->getState()->add(
			new IECoreGL::ShaderStateComponent( ShaderLoader::defaultShaderLoader(), TextureLoader::defaultTextureLoader(), "", "", IECoreGL::Shader::constantFragmentSource(), new CompoundObject )
		);

		if( axes == Style::X )
		{
			group->setTransform( M44f().rotate( V3f( 0, 0, -M_PI / 2.0f ) ) );
		}
		else if( axes == Style::Z )
		{
			group->setTransform( M44f().rotate( V3f( M_PI / 2.0f, 0, 0 ) ) );
		}
	}

	handles[axes] = group;
	return group;
}

IECoreGL::StatePtr disabledState()
{
	static IECoreGL::StatePtr s;
	if( s )
	{
		return s;
	}

	s = new IECoreGL::State( /* complete = */ false );
	s->add( new IECoreGL::Color( Color4f( 0.4, 0.4, 0.4, 1.0 ) ), /* override = */ true );

	return s;
}

// - p is connection destination (guaranteed to be contained within the frame)
// - v is the vector between source and destination
V3f auxiliaryConnectionArrowPosition( const Box2f &dstNodeFrame, const V3f &p, const V3f &v )
{
	const float offset = 1.0;

	float xT = std::numeric_limits<float>::max();
	if( v.x > 0 )
	{
		xT = ( offset + dstNodeFrame.max.x - p.x ) / v.x;
	}
	else if( v.x < 0 )
	{
		xT = ( offset + p.x - dstNodeFrame.min.x ) / -v.x;
	}

	float yT = std::numeric_limits<float>::max();
	if( v.y > 0 )
	{
		yT = ( offset + dstNodeFrame.max.y - p.y ) / v.y;
	}
	else if( v.y < 0 )
	{
		yT = ( offset + p.y - dstNodeFrame.min.y ) / -v.y;
	}

	const float t = min( min( xT, yT ), 1.0f );
	return p + v * t;
}

float luminance( const Color3f &c )
{
	return c.dot( V3f( 0.2126, 0.7152, 0.0722 ) );
}

} // namespace

//////////////////////////////////////////////////////////////////////////
// StandardStyle
//////////////////////////////////////////////////////////////////////////

IE_CORE_DEFINERUNTIMETYPED( StandardStyle );

StandardStyle::StandardStyle()
	:	m_highlightState( new IECoreGL::State( /* complete = */ false ) ),
		m_pixelSize( 0.0f ),
		m_nodeHighlightMode( NodeHighlightMode::Fill ),
		m_nodeRingWidth( 2.0f ),
		m_nodeRingOffset( 4.0f ),
		m_nodeFocusMode( NodeFocusMode::Region ),
		m_backdropCornerRadius( 0.0f ),
		m_graphGridVisible( false ),
		m_connectionMaxWidth( 1.5f ),
		m_connectionMinWidth( 0.5f ),
		m_auxiliaryConnectionWidth( 0.2f ),
		m_connectionDashLength( 1.4f ),
		m_connectionGapLength( 1.0f )
{
	m_colors.fill( Color3f( -1.0f ) );
	for( auto &state : m_axesStates )
	{
		state = new IECoreGL::State( /* complete = */ false );
	}

	setFont( LabelText, FontLoader::defaultFontLoader()->load( "VeraBd.ttf" ) );
	setFontScale( LabelText, 1.0f );

	setFont( BodyText, FontLoader::defaultFontLoader()->load( "Vera.ttf" ) );
	setFontScale( BodyText, 1.0f );

	setFont( HeadingText, FontLoader::defaultFontLoader()->load( "VeraBd.ttf" ) );
	setFontScale( HeadingText, 2.0f );

	setColor( BackgroundColor, Color3f( 0.1 ) );
	setColor( SunkenColor, Color3f( 0.1 ) );
	setColor( RaisedColor, Color3f( 0.4 ) );
	setColor( ForegroundColor, Color3f( 0.9 ) );
	setColor( HighlightColor, Color3f( 0.466, 0.612, 0.741 ) );
	setColor( ConnectionColor, Color3f( 0.6, 0.6, 0.6 ) );
	setColor( AuxiliaryConnectionColor, Color3f( 0.3, 0.45, 0.3 ) );
	setColor( AnimationCurveColor, Color3f( 1.0, 1.0, 1.0 ) );
	setColor( FocusRegionColor, Color3f( 0.878f ) );
	setColor( DisabledBlendColor, Color3f( 0.26f ) );
	setColor( BypassLineColor, Color3f( 0.2f ) );
	setColor( BypassLineActiveColor, Color3f( 0.1f ) );
	setColor( BypassLineDynamicColor, Color3f( 240 / 255.0f, 220 / 255.0f, 40 / 255.0f ) );
	setColor( XAxisColor, Color3f( 0.73f, 0.17f, 0.17f ) );
	setColor( YAxisColor, Color3f( 0.2f, 0.57f, 0.2f ) );
	setColor( ZAxisColor, Color3f( 0.2f, 0.36f, 0.74f ) );
	setColor( NodeBorderColor, Color3f( 0.15f ) );
}

StandardStyle::~StandardStyle()
{
}

void StandardStyle::bind( const Style *currentStyle ) const
{

	// Compute pixel size so we can do effects that are a fixed size in pixels.
	// We do this using glGet, which can be a performance hazard, but hopefully people
	// don't actually use custom styles, in which case the StandardStyle will only be
	// bound once per frame.
	//
	// Also note: this is based on whatever the current pixel size is - during a selection render,
	// it will be set to much smaller selection pixels.  It seems like it would be better to always
	// scale based on the pixels of the main render - if trying to click on something that is a fixed
	// size in the GL display, it should be that same size when trying to select it.  But this good
	// enough for now to slightly thicken connections when zoomed out.
	M44f viewTransform;
	glGetFloatv( GL_MODELVIEW_MATRIX, viewTransform.getValue() );
	M44f projectionTransform;
	glGetFloatv( GL_PROJECTION_MATRIX, projectionTransform.getValue() );
	M44f combinedInverse = projectionTransform.inverse() * viewTransform.inverse();
	int viewport[4];
	glGetIntegerv( GL_VIEWPORT, viewport );
	m_pixelSize = 2.0f * combinedInverse[0][0] / viewport[2];

	if( currentStyle && currentStyle->typeId()==staticTypeId() )
	{
		// binding the shader is actually quite an expensive operation
		// in GL terms, so it's best to avoid it if we know the previous
		// style already bound it anyway.
		return;
	}

	glBlendFuncSeparate( GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA );
	glUseProgram( shader()->program() );

	if( IECoreGL::Selector *selector = IECoreGL::Selector::currentSelector() )
	{
		if( selector->mode() == Selector::IDRender )
		{
			selector->pushIDShader( shader() );
		}
	}
}

Imath::Box3f StandardStyle::characterBound( TextType textType ) const
{
	Imath::Box2f b = m_fonts[textType]->coreFont()->bound();
	return Imath::Box3f(
		m_fontScales[textType] * Imath::V3f( b.min.x, b.min.y, 0 ),
		m_fontScales[textType] * Imath::V3f( b.max.x, b.max.y, 0 )
	);
}

Imath::Box3f StandardStyle::textBound( TextType textType, const std::string &text ) const
{
	Imath::Box2f b = m_fonts[textType]->coreFont()->bound( text );
	return Imath::Box3f(
		m_fontScales[textType] * Imath::V3f( b.min.x, b.min.y, 0 ),
		m_fontScales[textType] * Imath::V3f( b.max.x, b.max.y, 0 )
	);
}

void StandardStyle::renderText( TextType textType, const std::string &text, State state, const Imath::Color4f *userColor ) const
{
	glEnable( GL_TEXTURE_2D );
	glActiveTexture( GL_TEXTURE0 );
	m_fonts[textType]->texture()->bind();
	glTexParameteri( GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR );
	glTexParameteri( GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR );
	glTexParameterf( GL_TEXTURE_2D, GL_TEXTURE_LOD_BIAS, -1.25 );

	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureParameter, 0 );
	/// \todo IECore is currently providing sRGB data in IECore::Font::image() and therefore
	/// in IECoreGL::Font::texture(). Either we should change image() to return linear data,
	/// or use the sRGB texture extension in IECoreGL::Font::texture() to ensure that data is
	/// automatically linearised before arriving in the shader.
	glUniform1i( g_textureTypeParameter, 2 );

	if( userColor )
	{
		glColor( *userColor );
	}
	else
	{
		glColor( colorForState( ForegroundColor, state ) );
	}

	glPushMatrix();

		glScalef( m_fontScales[textType], m_fontScales[textType], m_fontScales[textType] );
		m_fonts[textType]->renderSprites( text );

	glPopMatrix();
}

void StandardStyle::renderWrappedText( TextType textType, const std::string &text, const Imath::Box2f &bound, State state ) const
{
	IECoreGL::Font *glFont = m_fonts[textType].get();
	const IECoreScene::Font *coreFont = glFont->coreFont();

	const float spaceWidth = coreFont->bound().size().x * 0.25;
	const float descent = coreFont->bound().min.y;
	const float newlineHeight = coreFont->bound().size().y * 1.2;

	V2f cursor( bound.min.x, bound.max.y - coreFont->bound().size().y );

	using Tokenizer = boost::tokenizer<boost::char_separator<char> >;
	boost::char_separator<char> separator( "", " \n\t" );
	Tokenizer tokenizer( text, separator );
	Tokenizer::iterator it = tokenizer.begin();
	while( it != tokenizer.end() && ( cursor.y + descent ) > bound.min.y )
	{
		if( *it == "\n" )
		{
			cursor.x = bound.min.x;
			cursor.y -= newlineHeight;
		}
		else if( *it == " " )
		{
			cursor.x += spaceWidth;
		}
		else if( *it == "\t" )
		{
			cursor.x += spaceWidth	* 4;
		}
		else
		{
			const float width = coreFont->bound( *it ).size().x;
			if( cursor.x + width > bound.max.x )
			{
				cursor.x = bound.min.x;
				cursor.y -= newlineHeight;
				// moving the cursor down might have sent us
				// out of the bound, in which case we must stop.
				if( ( cursor.y + descent ) < bound.min.y )
				{
					break;
				}
			}

			glPushMatrix();
				glTranslatef( cursor.x, cursor.y, 0.0f );
				renderText( textType, *it, state );
				cursor.x += width;
			glPopMatrix();
		}

		++it;
	}
}

void StandardStyle::renderFrame( const Imath::Box2f &frame, float borderWidth, State state ) const
{
	renderNodeFrame( frame, borderWidth, state );
}

void StandardStyle::renderNodeFrame( const Imath::Box2f &contents, float borderWidth, State state, const Imath::Color3f *userColor ) const
{
	if( m_nodeHighlightMode == NodeHighlightMode::Ring )
	{
		const bool forSelection = IECoreGL::Selector::currentSelector() != nullptr;

		// Preserve exact outer box size while giving rectangular node cards
		// the sleeker 8px-style corner radius (oval nodes pass borderWidth > 0.78).
		Box2f frameContents = contents;
		float frameRadius = borderWidth;
		if( borderWidth <= 0.55f )
		{
			const Box2f fullBox( contents.min - V2f( borderWidth ), contents.max + V2f( borderWidth ) );
			const V2f fullSize = fullBox.size();
			const float targetRadius = std::min( 0.78f, std::min( fullSize.x, fullSize.y ) * 0.45f );
			if( targetRadius > borderWidth )
			{
				frameRadius = targetRadius;
				frameContents = Box2f( fullBox.min + V2f( frameRadius ), fullBox.max - V2f( frameRadius ) );
			}
		}

		if( !forSelection )
		{
			// Subtle drop shadow directly behind card
			glUniform1i( g_isCurveParameter, 0 );
			glUniform1i( g_borderParameter, 1 );
			const Box2f shadowBox(
				frameContents.min - V2f( frameRadius ) + V2f( 0.0f, -0.22f ),
				frameContents.max + V2f( frameRadius ) + V2f( 0.0f, -0.22f )
			);
			const V2f shadowCorners = V2f( frameRadius ) / shadowBox.size();
			glUniform2f( g_borderRadiusParameter, shadowCorners.x, shadowCorners.y );
			glUniform1f( g_borderWidthParameter, 0.0f );
			glUniform1f( g_ringWidthParameter, 0.0f );
			glUniform1i( g_edgeAntiAliasingParameter, 0 );
			glUniform1i( g_textureTypeParameter, 0 );
			const float shadowAlpha = luminance( m_colors[BackgroundColor] ) > 0.5f ? 0.11f : 0.28f;
			glColor4f( 0.0f, 0.0f, 0.0f, shadowAlpha );
			glBegin( GL_QUADS );
				glTexCoord2f( 0, 0 ); glVertex2f( shadowBox.min.x, shadowBox.min.y );
				glTexCoord2f( 0, 1 ); glVertex2f( shadowBox.min.x, shadowBox.max.y );
				glTexCoord2f( 1, 1 ); glVertex2f( shadowBox.max.x, shadowBox.max.y );
				glTexCoord2f( 1, 0 ); glVertex2f( shadowBox.max.x, shadowBox.min.y );
			glEnd();
		}

		if( state == HighlightedState )
		{
			const float ringWidth = m_nodeRingWidth * m_pixelSize;
			const float ringOffset = m_nodeRingOffset * m_pixelSize;
			// Clamp ring extent to StandardNodeGadget::renderBound() padding (2.0 graph units).
			const float maxRingExtent = 2.0f;
			const float clampedTotal = std::min( ringOffset + ringWidth, maxRingExtent );
			const float clampedWidth = std::min( ringWidth, clampedTotal );
			if( clampedWidth > 0.0f )
			{
				const float outerPadding = frameRadius + clampedTotal;
				if( !forSelection )
				{
					// Translucent 7% azure inner halo between card and ring
					const Box2f haloBox( frameContents.min - V2f( outerPadding ), frameContents.max + V2f( outerPadding ) );
					const V2f haloCorners = V2f( outerPadding ) / haloBox.size();
					glUniform1i( g_isCurveParameter, 0 );
					glUniform1i( g_borderParameter, 1 );
					glUniform2f( g_borderRadiusParameter, haloCorners.x, haloCorners.y );
					glUniform1f( g_borderWidthParameter, 0.0f );
					glUniform1f( g_ringWidthParameter, 0.0f );
					glUniform1i( g_edgeAntiAliasingParameter, 0 );
					glUniform1i( g_textureTypeParameter, 0 );
					const Color3f &hc = m_colors[HighlightColor];
					glColor4f( hc.x, hc.y, hc.z, 0.08f );
					glBegin( GL_QUADS );
						glTexCoord2f( 0, 0 ); glVertex2f( haloBox.min.x, haloBox.min.y );
						glTexCoord2f( 0, 1 ); glVertex2f( haloBox.min.x, haloBox.max.y );
						glTexCoord2f( 1, 1 ); glVertex2f( haloBox.max.x, haloBox.max.y );
						glTexCoord2f( 1, 0 ); glVertex2f( haloBox.max.x, haloBox.min.y );
					glEnd();
				}
				const float ringFraction = std::min( clampedWidth / outerPadding, 1.0f );
				renderFrameInternal( frameContents, outerPadding, 0.0f, m_colors[HighlightColor], ringFraction );
			}
			renderFrameInternal( frameContents, frameRadius, 0.13f / frameRadius, colorForState( RaisedColor, NormalState, userColor ) );
			return;
		}

		renderFrameInternal( frameContents, frameRadius, 0.13f / frameRadius, colorForState( RaisedColor, state, userColor ) );
		return;
	}

	renderFrameInternal( contents, borderWidth, 0.15f / borderWidth, colorForState( RaisedColor, state, userColor ) );
}

void StandardStyle::renderNodeFocusRegion( const Imath::Box2f &contents, float borderWidth, State state ) const
{
	if( m_nodeFocusMode == NodeFocusMode::Badge )
	{
		const std::string label = "FOCUS";
		const float textScale = 0.68f;
		const Box3f rawTextBound = textBound( LabelText, label );
		const Box3f rawCharBound = characterBound( LabelText );
		const float textWidth = rawTextBound.size().x * textScale;
		const float textHeight = rawCharBound.size().y * textScale;

		const float padX = 0.6f;
		const float padY = 0.34f;
		const float iconWidth = 1.05f;
		const float iconGap = 0.35f;
		const float pillCorner = 0.42f;
		const float badgeLeft = contents.min.x + 0.15f;
		const float badgeBottom = contents.max.y + 0.45f;
		const float totalWidth = padX + iconWidth + iconGap + textWidth + padX;
		const float totalHeight = textHeight + 2.0f * padY;

		const Box2f innerBox(
			V2f( badgeLeft + pillCorner, badgeBottom + pillCorner ),
			V2f( badgeLeft + totalWidth - pillCorner, badgeBottom + totalHeight - pillCorner )
		);
		renderFrameInternal( innerBox, pillCorner, 0.0f, m_colors[FocusRegionColor] );

		// Crisp eye glyph with automatic ink contrast against FocusRegionColor
		const Color4f badgeInk = luminance( m_colors[FocusRegionColor] ) > 0.45f
			? Color4f( 0.043f, 0.071f, 0.125f, 1.0f )
			: Color4f( 1.0f, 1.0f, 1.0f, 1.0f );
		const float eyeCx = badgeLeft + padX + iconWidth * 0.5f;
		const float eyeCy = badgeBottom + totalHeight * 0.5f;
		const float eyeRx = iconWidth * 0.48f;
		const float eyeRy = textHeight * 0.36f;

		glUniform1i( g_isCurveParameter, 0 );
		glUniform1i( g_borderParameter, 0 );
		glUniform1i( g_edgeAntiAliasingParameter, 0 );
		glUniform1i( g_textureTypeParameter, 0 );
		glColor( badgeInk );

		GLfloat prevLineWidth = 1.0f;
		glGetFloatv( GL_LINE_WIDTH, &prevLineWidth );
		glEnable( GL_LINE_SMOOTH );
		glLineWidth( 1.4f );
		glBegin( GL_LINE_LOOP );
			const int eyeSteps = 16;
			for( int i = 0; i < eyeSteps; ++i )
			{
				const float a = 2.0f * (float)M_PI * i / eyeSteps;
				const float x = cosf( a ) * eyeRx;
				const float y = sinf( a ) * eyeRy * ( 1.0f - 0.15f * fabsf( cosf( a ) ) );
				glVertex2f( eyeCx + x, eyeCy + y );
			}
		glEnd();
		glLineWidth( prevLineWidth );

		// Pupil disc
		const float pupilR = eyeRy * 0.45f;
		glBegin( GL_TRIANGLE_FAN );
			glVertex2f( eyeCx, eyeCy );
			for( int i = 0; i <= 12; ++i )
			{
				const float a = 2.0f * (float)M_PI * i / 12;
				glVertex2f( eyeCx + cosf( a ) * pupilR, eyeCy + sinf( a ) * pupilR );
			}
		glEnd();

		glPushMatrix();
			glTranslatef( badgeLeft + padX + iconWidth + iconGap - rawTextBound.min.x * textScale, badgeBottom + padY, 0.0f );
			glScalef( textScale, textScale, 1.0f );
			renderText( LabelText, label, Style::NormalState, &badgeInk );
		glPopMatrix();
		return;
	}

	renderFrameInternal( contents, borderWidth, 0.0f, m_colors[FocusRegionColor] );
}

void StandardStyle::renderNodule( float radius, State state, const Imath::Color3f *userColor ) const
{
	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 1 );
	glUniform2f( g_borderRadiusParameter, 0.5f, 0.5f );
	glUniform1f( g_borderWidthParameter, 0.2f );
	glUniform3fv( g_borderColorParameter, 1, Color3f( 0.15f ).getValue() );
	glUniform1f( g_ringWidthParameter, 0.0f );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	glColor( colorForState( RaisedColor, state, userColor ) );

	glBegin( GL_QUADS );

		glTexCoord2f( 0, 0 );
		glVertex2f( -radius, -radius );
		glTexCoord2f( 0, 1 );
		glVertex2f( radius, -radius );
		glTexCoord2f( 1, 1 );
		glVertex2f( radius, radius );
		glTexCoord2f( 1, 0 );
		glVertex2f( -radius, radius );

	glEnd();
}

void StandardStyle::renderNodule( float radius, NoduleShape shape, const Imath::V2f &axis, State state, const Imath::Color3f *userColor ) const
{
	if( shape == NoduleShape::Circle )
	{
		renderNodule( radius, state, userColor );
		return;
	}

	const bool ringMode = m_nodeHighlightMode == NodeHighlightMode::Ring;
	const bool isLight = luminance( m_colors[BackgroundColor] ) > 0.5f;
	const Color3f portBorder = ringMode
		? ( isLight ? m_colors[RaisedColor] : Color3f( 0.08f, 0.09f, 0.11f ) )
		: Color3f( 0.15f );
	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 1 );
	glUniform3fv( g_borderColorParameter, 1, portBorder.getValue() );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	glColor( colorForState( RaisedColor, state, userColor ) );

	if( shape == NoduleShape::Capsule )
	{
		const float majorScale = ringMode ? 1.60f : 1.45f;
		const float minorRatio = ringMode ? 0.66f : 0.52f;
		const bool vertical = fabsf( axis.x ) > fabsf( axis.y );
		const float hx = vertical ? radius * minorRatio : radius * majorScale;
		const float hy = vertical ? radius * majorScale : radius * minorRatio;
		const float rx = vertical ? 0.5f : 0.5f * ( minorRatio / majorScale );
		const float ry = vertical ? 0.5f * ( minorRatio / majorScale ) : 0.5f;

		glUniform2f( g_borderRadiusParameter, rx, ry );
		glUniform1f( g_borderWidthParameter, 0.22f );
		glUniform1f( g_ringWidthParameter, 0.0f );

		glBegin( GL_QUADS );

			glTexCoord2f( 0, 0 );
			glVertex2f( -hx, -hy );
			glTexCoord2f( 1, 0 );
			glVertex2f( hx, -hy );
			glTexCoord2f( 1, 1 );
			glVertex2f( hx, hy );
			glTexCoord2f( 0, 1 );
			glVertex2f( -hx, hy );

		glEnd();
	}
	else if( shape == NoduleShape::Diamond )
	{
		const float r = radius * ( ringMode ? 1.22f : 1.08f );
		glUniform2f( g_borderRadiusParameter, 0.15f, 0.15f );
		glUniform1f( g_borderWidthParameter, 0.22f );
		glUniform1f( g_ringWidthParameter, 0.0f );

		glBegin( GL_QUADS );

			glTexCoord2f( 0, 0 );
			glVertex2f( 0.0f, -r );
			glTexCoord2f( 1, 0 );
			glVertex2f( r, 0.0f );
			glTexCoord2f( 1, 1 );
			glVertex2f( 0.0f, r );
			glTexCoord2f( 0, 1 );
			glVertex2f( -r, 0.0f );

		glEnd();
	}
	else if( shape == NoduleShape::Ring )
	{
		// Fill interior with canvas background so the node edge does not cut through the hollow ring.
		const float innerR = radius * 0.75f;
		glUniform2f( g_borderRadiusParameter, 0.5f, 0.5f );
		glUniform1f( g_borderWidthParameter, 0.0f );
		glUniform1f( g_ringWidthParameter, 0.0f );
		glColor( m_colors[BackgroundColor] );

		glBegin( GL_QUADS );

			glTexCoord2f( 0, 0 );
			glVertex2f( -innerR, -innerR );
			glTexCoord2f( 0, 1 );
			glVertex2f( innerR, -innerR );
			glTexCoord2f( 1, 1 );
			glVertex2f( innerR, innerR );
			glTexCoord2f( 1, 0 );
			glVertex2f( -innerR, innerR );

		glEnd();

		glColor( colorForState( RaisedColor, state, userColor ) );
		glUniform1f( g_ringWidthParameter, 0.42f );

		glBegin( GL_QUADS );

			glTexCoord2f( 0, 0 );
			glVertex2f( -radius, -radius );
			glTexCoord2f( 0, 1 );
			glVertex2f( radius, -radius );
			glTexCoord2f( 1, 1 );
			glVertex2f( radius, radius );
			glTexCoord2f( 1, 0 );
			glVertex2f( -radius, radius );

		glEnd();

		glUniform1f( g_ringWidthParameter, 0.0f );
	}
	else if( shape == NoduleShape::HollowCapsule )
	{
		const float majorScale = ringMode ? 1.60f : 1.45f;
		const float minorRatio = ringMode ? 0.66f : 0.52f;
		const bool vertical = fabsf( axis.x ) > fabsf( axis.y );
		const float hx = vertical ? radius * minorRatio : radius * majorScale;
		const float hy = vertical ? radius * majorScale : radius * minorRatio;
		const float rx = vertical ? 0.5f : 0.5f * ( minorRatio / majorScale );
		const float ry = vertical ? 0.5f * ( minorRatio / majorScale ) : 0.5f;

		// Fill interior with canvas background so the node edge does not cut through
		glUniform2f( g_borderRadiusParameter, rx, ry );
		glUniform1f( g_borderWidthParameter, 0.0f );
		glUniform1f( g_ringWidthParameter, 0.0f );
		glColor( m_colors[BackgroundColor] );

		glBegin( GL_QUADS );
			glTexCoord2f( 0, 0 ); glVertex2f( -hx * 0.88f, -hy * 0.88f );
			glTexCoord2f( 1, 0 ); glVertex2f( hx * 0.88f, -hy * 0.88f );
			glTexCoord2f( 1, 1 ); glVertex2f( hx * 0.88f, hy * 0.88f );
			glTexCoord2f( 0, 1 ); glVertex2f( -hx * 0.88f, hy * 0.88f );
		glEnd();

		glColor( colorForState( RaisedColor, state, userColor ) );
		glUniform1f( g_ringWidthParameter, 0.42f );

		glBegin( GL_QUADS );
			glTexCoord2f( 0, 0 ); glVertex2f( -hx, -hy );
			glTexCoord2f( 1, 0 ); glVertex2f( hx, -hy );
			glTexCoord2f( 1, 1 ); glVertex2f( hx, hy );
			glTexCoord2f( 0, 1 ); glVertex2f( -hx, hy );
		glEnd();

		glUniform1f( g_ringWidthParameter, 0.0f );
	}
}

void StandardStyle::renderConnection( const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent, State state, const Imath::Color3f *userColor ) const
{
	renderConnection( srcPosition, srcTangent, dstPosition, dstTangent, state, userColor, ConnectionOptions() );
}

void StandardStyle::renderConnection( const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent, State state, const Imath::Color3f *userColor, const ConnectionOptions &options ) const
{
	const float widthScale = max( 0.0f, options.widthScale );
	float connectionWidth = min( m_connectionMaxWidth, max( m_connectionMinWidth, m_pixelSize * 3.0f ) ) * widthScale;

	const bool useDash = options.dashed && m_connectionDashLength > 0.0f;
	if( useDash )
	{
		const float curveLength = ( dstPosition - srcPosition ).length() + 2.0f * g_endPointSize;
		glUniform1f( g_dashLengthParameter, m_connectionDashLength );
		glUniform1f( g_gapLengthParameter, m_connectionGapLength );
		glUniform1f( g_curveLengthParameter, curveLength );
	}
	else
	{
		glUniform1f( g_dashLengthParameter, 0.0f );
	}

	const bool forSelection = IECoreGL::Selector::currentSelector() != nullptr;
	Color3f wireColor = colorForState( ConnectionColor, state, userColor );

	if( m_nodeHighlightMode == NodeHighlightMode::Ring && !forSelection )
	{
		if( state == HighlightedState )
		{
			// Subtle azure glow under hovered/selected wire
			glUniform1f( g_lineWidthParameter, connectionWidth * 2.1f );
			glColor4f( wireColor.x, wireColor.y, wireColor.z, 0.22f );
			renderConnectionInternal( srcPosition, srcTangent, dstPosition, dstTangent );
			connectionWidth *= 1.25f;
		}
		else if( options.upstreamHighlighted )
		{
			// Upstream active path increases contrast against the canvas (+width & subtle glow)
			const bool isLight = luminance( m_colors[BackgroundColor] ) > 0.5f;
			wireColor = isLight ? Color3f( 0.173f, 0.204f, 0.259f ) : Color3f( 0.667f, 0.690f, 0.725f );
			glUniform1f( g_lineWidthParameter, connectionWidth * 1.9f );
			glColor4f( wireColor.x, wireColor.y, wireColor.z, isLight ? 0.16f : 0.11f );
			renderConnectionInternal( srcPosition, srcTangent, dstPosition, dstTangent );
			connectionWidth *= 1.25f;
		}
	}

	glUniform1f( g_lineWidthParameter, connectionWidth );
	glColor( wireColor );

	renderConnectionInternal( srcPosition, srcTangent, dstPosition, dstTangent );

	if( useDash )
	{
		glUniform1f( g_dashLengthParameter, 0.0f );
	}

	// Crisp midpoint direction chevron (>) when themed and wire is long enough
	if( m_nodeHighlightMode == NodeHighlightMode::Ring && !forSelection && m_pixelSize < 0.28f )
	{
		const V3f rawDelta = dstPosition - srcPosition;
		const float wireLen = rawDelta.length();
		if( wireLen > 5.0f )
		{
			const V3f dir0 = rawDelta / wireLen;
			const V3f t0 = srcTangent != V3f( 0 ) ? srcTangent : dir0;
			const V3f t1 = dstTangent != V3f( 0 ) ? dstTangent : -dir0;
			const V3f oc0 = srcPosition + t0 * g_endPointSize;
			const V3f oc1 = dstPosition + t1 * g_endPointSize;
			const V3f seg = oc1 - oc0;
			const float segLen = seg.length();
			if( segLen > 1.5f )
			{
				const V3f mid = 0.5f * ( oc0 + oc1 );
				const V3f fwd = seg / segLen;
				const V3f perp( -fwd.y, fwd.x, 0.0f );
				const float chevLen = std::max( 0.42f, std::min( 0.72f, connectionWidth * 0.95f ) );
				const float chevHalfW = chevLen * 0.68f;
				const V3f tip = mid + fwd * ( chevLen * 0.5f );
				const V3f back = mid - fwd * ( chevLen * 0.5f );

				glUniform1i( g_isCurveParameter, 0 );
				glUniform1i( g_borderParameter, 0 );
				glUniform1i( g_edgeAntiAliasingParameter, 0 );
				glUniform1i( g_textureTypeParameter, 0 );
				glColor( wireColor );

				glBegin( GL_TRIANGLES );
					glVertex2f( tip.x, tip.y );
					glVertex2f( back.x + perp.x * chevHalfW, back.y + perp.y * chevHalfW );
					glVertex2f( back.x - perp.x * chevHalfW, back.y - perp.y * chevHalfW );
				glEnd();
			}
		}
	}
}

void StandardStyle::renderAuxiliaryConnection( const Imath::Box2f &srcNodeFrame, const Imath::Box2f &dstNodeFrame, State state ) const
{
	glUniform1i( g_isCurveParameter, 1 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 1 );
	glUniform1i( g_textureTypeParameter, 0 );
	glUniform1f( g_lineWidthParameter, m_auxiliaryConnectionWidth );
	glUniform1f( g_dashLengthParameter, 0.0f );

	glColor( colorForState( AuxiliaryConnectionColor, state ) );

	// Get basic properties of a line between the src and dst nodes

	V3f p0( srcNodeFrame.center().x, srcNodeFrame.center().y, 0 );
	V3f p1( dstNodeFrame.center().x, dstNodeFrame.center().y, 0 );

	const V3f direction = ( p1 - p0 ).normalized();
	const V3f normal( direction.y, -direction.x, 0 );

	// Offset the line slightly to one side. This separates connections
	// going in opposite directions between the same two nodes.

	p0 += normal * 0.3f;
	p1 += normal * 0.3f;

	// Draw the line

	glUniform3fv( g_v0Parameter, 1, ( p0 ).getValue() );
	glUniform3fv( g_v1Parameter, 1, ( p1 ).getValue() );
	glUniform3fv( g_t0Parameter, 1, ( direction ).getValue() );
	glUniform3fv( g_t1Parameter, 1, ( -direction ).getValue() );

	glCallList( connectionDisplayList() );

	// Draw a little arrow to indicate connection direction.

	const V3f tip = auxiliaryConnectionArrowPosition( dstNodeFrame, p1, p0 - p1 );

	const V3f leftDir = -direction + normal * 0.5f;
	const V3f rightDir = -direction - normal * 0.5f;

	glUniform3fv( g_v0Parameter, 1, ( tip ).getValue() );
	glUniform3fv( g_v1Parameter, 1, ( tip + leftDir * 0.75 ).getValue() );
	glUniform3fv( g_t0Parameter, 1, ( leftDir ).getValue() );
	glUniform3fv( g_t1Parameter, 1, ( -leftDir ).getValue() );

	glCallList( connectionDisplayList() );

	glUniform3fv( g_v1Parameter, 1, ( tip + rightDir * 0.75 ).getValue() );
	glUniform3fv( g_t0Parameter, 1, ( rightDir ).getValue() );
	glUniform3fv( g_t1Parameter, 1, ( -rightDir ).getValue() );

	glCallList( connectionDisplayList() );

}

void StandardStyle::renderAuxiliaryConnection( const Imath::V2f &srcPosition, const Imath::V2f &srcTangent, const Imath::V2f &dstPosition, const Imath::V2f &dstTangent, State state ) const
{
	glUniform1f( g_lineWidthParameter, m_auxiliaryConnectionWidth );
	glUniform1f( g_dashLengthParameter, 0.0f );
	glColor( colorForState( AuxiliaryConnectionColor, state ) );

	const V3f p0( srcPosition.x, srcPosition.y, 0 );
	const V3f p1( dstPosition.x, dstPosition.y, 0 );
	const V3f t0( srcTangent.x, srcTangent.y, 0 );
	const V3f t1( dstTangent.x, dstTangent.y, 0 );

	renderConnectionInternal( p0, t0, p1, t1 );
}

Imath::V3f StandardStyle::closestPointOnConnection( const Imath::V3f &p, const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent ) const
{
	V3f dir = ( dstPosition - srcPosition ).normalized();

	V3f offsetCenter0 = srcPosition + ( srcTangent != V3f( 0 ) ? srcTangent :  dir ) * g_endPointSize;
	V3f offsetCenter1 = dstPosition + ( dstTangent != V3f( 0 ) ? dstTangent :  -dir ) * g_endPointSize;

	float straightSegmentLength = ( offsetCenter0 - offsetCenter1 ).length();

	if( straightSegmentLength < 2.0f * g_endPointSize )
	{
		// The curve is short enough that there is no straight segment, and the rendering code will
		// have to do something a bit fancier to compute the actual curve radius, but inserting dots into
		// exceedingly short curves isn't that common, lets just do a simple and fairly reasonable thing,
		// and take the center point.
		return 0.5f * ( dstPosition + srcPosition );
	}
	else
	{
		V3f straightSegmentCenter = 0.5f * ( offsetCenter0 + offsetCenter1 );
		V3f straightSegmentDir = ( offsetCenter0 - offsetCenter1 ).normalized();

		float alongSegment = ( p - straightSegmentCenter ).dot( straightSegmentDir );
		float clampDist = straightSegmentLength * 0.5f - g_endPointSize;
		alongSegment = std::max( -clampDist, std::min( clampDist, alongSegment ) );

		return straightSegmentCenter + alongSegment * straightSegmentDir;
	}

}

Imath::V2f StandardStyle::renderAnnotation( const Imath::V2f &origin, const std::string &text, State state, const Imath::Color3f *userColor ) const
{
	const Box3f textBounds = textBound( BodyText, text );
	if( textBounds.isEmpty() )
	{
		return origin;
	}

	const float padding = 0.5;
	const float borderWidth = 0.1;
	const float spacing = 0.25;
	const Color3f defaultColor( 0.05 );
	const Box3f characterBound = this->characterBound( BodyText );

	glPushMatrix();

		IECoreGL::glTranslate( origin + V2f( padding, -padding - characterBound.max.y ) );

		const Color4f darkGrey( 0.1, 0.1, 0.1, 1.0 );
		const Color4f midGrey( 0.65, 0.65, 0.65, 1.0 );

		renderFrameInternal(
			Box2f( V2f( 0, textBounds.min.y ), V2f( textBounds.max.x, characterBound.max.y ) ),
			padding, borderWidth, colorForState( RaisedColor, state, userColor )
		);

		const Color3f &color = userColor ? *userColor : defaultColor;
		renderText(
			Style::BodyText, text, Style::NormalState,
			luminance( color ) > 0.4 ? &darkGrey : &midGrey
		);

	glPopMatrix();

	return origin - V2f( 0, characterBound.max.y - textBounds.min.y + padding * 2 + spacing );
}

void StandardStyle::renderSolidRectangle( const Imath::Box2f &box ) const
{
	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	glBegin( GL_QUADS );

		glVertex2f( box.min.x, box.min.y );
		glVertex2f( box.min.x, box.max.y );
		glVertex2f( box.max.x, box.max.y );
		glVertex2f( box.max.x, box.min.y );

	glEnd();
}

void StandardStyle::renderRectangle( const Imath::Box2f &box ) const
{
	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	glBegin( GL_LINE_LOOP );

		glVertex2f( box.min.x, box.min.y );
		glVertex2f( box.min.x, box.max.y );
		glVertex2f( box.max.x, box.max.y );
		glVertex2f( box.max.x, box.min.y );

	glEnd();
}

void StandardStyle::renderAnimationCurve( const std::vector< Imath::V2f > &vertices, const bool inKeyRange, const State state, const Imath::Color3f *const userColor ) const
{

	bool const selectMode = ( IECoreGL::Selector::currentSelector() != nullptr );

	// shader state

	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1f( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	// set colour

	if( ! selectMode )
	{
		glColor( colorForState( AnimationCurveColor, state, userColor ) );
	}

	// set line width

	GLfloat lineWidth;
	glGetFloatv( GL_LINE_WIDTH, & lineWidth );
	const bool lineSmooth = ( glIsEnabled( GL_LINE_SMOOTH ) == GL_TRUE );
	if( selectMode )
	{
		glDisable( GL_LINE_SMOOTH );
		glLineWidth( 3.f );
	}
	else
	{
		glEnable( GL_LINE_SMOOTH );
		glLineWidth( 2.f );
	}

	// set line stipple (dotted line) when not drawing curve in range of keys

	GLint lineStippleRepeat = 0;
	GLint lineStipplePattern = 0;
	const bool lineStipple = ( glIsEnabled( GL_LINE_STIPPLE ) == GL_TRUE );
	if( ! inKeyRange && ! selectMode )
	{
		glGetIntegerv( GL_LINE_STIPPLE_REPEAT, & lineStippleRepeat );
		glGetIntegerv( GL_LINE_STIPPLE_PATTERN, & lineStipplePattern );
		glLineStipple( 2, 0x5555 );
		glEnable( GL_LINE_STIPPLE );
	}
	else
	{
		glDisable( GL_LINE_STIPPLE );
	}

	// draw vertices

	glBegin( GL_LINE_STRIP );

		for( const Imath::V2f
			*      it    = vertices.data(),
			*const itEnd = vertices.data() + vertices.size(); it != itEnd; ++it )
		{
			glVertex2f( it->x, it->y );
		}

	glEnd();

	// restore gl state

	glLineWidth( lineWidth );

	( lineSmooth )
		? glEnable( GL_LINE_SMOOTH )
		: glDisable( GL_LINE_SMOOTH );

	if( ! inKeyRange && ! selectMode )
	{
		glLineStipple( lineStippleRepeat, lineStipplePattern );
	}

	( lineStipple )
		? glEnable( GL_LINE_STIPPLE )
		: glDisable( GL_LINE_STIPPLE );
}

void StandardStyle::renderAnimationKey( const Imath::V2f &position, State state, float size, const Imath::Color3f *userColor ) const
{
	glColor( colorForState( AnimationCurveColor, state, userColor ) );
	renderSolidRectangle( Box2f( position - V2f( size ), position + V2f( size ) ) );
}

void StandardStyle::renderBackdrop( const Imath::Box2f &box, State state, const Imath::Color3f *userColor ) const
{
	if( m_backdropCornerRadius > 0.0f )
	{
		const V2f s = box.size();
		const float r = std::min( m_backdropCornerRadius, std::min( s.x, s.y ) * 0.45f );
		const Box2f inner( box.min + V2f( r ), box.max - V2f( r ) );
		if( state == HighlightedState )
		{
			const float ringW = std::max( 0.15f, m_pixelSize * 2.0f );
			renderFrameInternal( inner, r + ringW, 0.0f, m_colors[HighlightColor], std::min( ringW / ( r + ringW ), 1.0f ) );
		}
		renderFrameInternal( inner, r, std::min( 0.14f / std::max( r, 0.25f ), 0.35f ), userColor ? *userColor : m_colors[RaisedColor] );
		return;
	}

	glColor( userColor ? *userColor : m_colors[RaisedColor] );

	renderSolidRectangle( box );
	if( state == HighlightedState )
	{
		glColor( m_colors[HighlightColor] );
		renderRectangle( box );
	}
}

void StandardStyle::renderSelectionBox( const Imath::Box2f &box ) const
{
	V2f boxSize = box.size();
	float cornerRadius = min( 5.0f, min( boxSize.x, boxSize.y ) / 2.0f );

	V2f cornerSizes = V2f( cornerRadius ) / boxSize;
	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 1 );
	glUniform2f( g_borderRadiusParameter, cornerSizes.x, cornerSizes.y );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	Color4f c(
		m_colors[HighlightColor][0],
		m_colors[HighlightColor][1],
		m_colors[HighlightColor][2],
		0.25f
	);
	glColor( c );

	glBegin( GL_QUADS );

		glTexCoord2f( 0, 0 );
		glVertex2f( box.min.x, box.min.y );
		glTexCoord2f( 0, 1 );
		glVertex2f( box.min.x, box.max.y );
		glTexCoord2f( 1, 1 );
		glVertex2f( box.max.x, box.max.y );
		glTexCoord2f( 1, 0 );
		glVertex2f( box.max.x, box.min.y );

	glEnd();

}

void StandardStyle::renderHorizontalRule( const Imath::V2f &center, float length, State state ) const
{

	glColor( state == HighlightedState ? m_colors[HighlightColor] : m_colors[ForegroundColor] );

	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	glBegin( GL_LINES );

		glVertex2f( center.x - length / 2.0f, center.y );
		glVertex2f( center.x + length / 2.0f, center.y );

	glEnd();

}

void StandardStyle::renderTranslateHandle( Axes axes, State state ) const
{
	IECoreGL::State::bindBaseState();
	IECoreGL::State *glState = const_cast<IECoreGL::State *>( IECoreGL::State::defaultState() );
	IECoreGL::State::ScopedBinding axesColor( *m_axesStates[axes], *glState );
	IECoreGL::State::ScopedBinding highlight( *m_highlightState, *glState, state == HighlightedState );
	IECoreGL::State::ScopedBinding disabled( *disabledState(), *glState, state == DisabledState );
	const bool forSelection = IECoreGL::Selector::currentSelector() != nullptr;
	translateHandle( axes, forSelection )->render( glState );
}

void StandardStyle::renderRotateHandle( Axes axes, State state, const Imath::V3f &highlightVector ) const
{
	IECoreGL::State::bindBaseState();
	IECoreGL::State *glState = const_cast<IECoreGL::State *>( IECoreGL::State::defaultState() );
	IECoreGL::State::ScopedBinding axesColor( *m_axesStates[axes], *glState );
	IECoreGL::State::ScopedBinding highlight( *m_highlightState, *glState, state == HighlightedState );
	IECoreGL::State::ScopedBinding disabled( *disabledState(), *glState, state == DisabledState );

	const bool forSelection = IECoreGL::Selector::currentSelector() != nullptr;
	if( !forSelection && axes == XYZ )
	{
		// XYZ sphere holds out other handles, but does not draw.
		glColorMask( false, false, false, false );
	}
	rotateHandle( axes, forSelection )->render( glState );
	glColorMask( true, true, true, true );

	if( state == HighlightedState && axes == XYZ )
	{
		glPushMatrix();
		const M44f m = rotationMatrix( V3f( 0, 0, 1 ), highlightVector );
		glMultMatrixf( m.getValue() );
		rotateHandleXYZHighlight()->render( glState );
		glPopMatrix();
	}
}

void StandardStyle::renderScaleHandle( Axes axes, State state ) const
{
	IECoreGL::State::bindBaseState();
	IECoreGL::State *glState = const_cast<IECoreGL::State *>( IECoreGL::State::defaultState() );
	IECoreGL::State::ScopedBinding axesColor( *m_axesStates[axes], *glState );
	IECoreGL::State::ScopedBinding highlight( *m_highlightState, *glState, state == HighlightedState );
	IECoreGL::State::ScopedBinding disabled( *disabledState(), *glState, state == DisabledState );
	const bool forSelection = IECoreGL::Selector::currentSelector() != nullptr;
	scaleHandle( axes, forSelection )->render( glState );
}

void StandardStyle::renderImage( const Imath::Box2f &box, const IECoreGL::Texture *texture ) const
{
	glPushAttrib( GL_COLOR_BUFFER_BIT );

	// As the image is already pre-multiplied we need to change our blend mode.
	glBlendFunc( GL_ONE, GL_ONE_MINUS_SRC_ALPHA );

	glEnable( GL_TEXTURE_2D );
	glActiveTexture( GL_TEXTURE0 );
	texture->bind();

	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureParameter, 0 );
	glUniform1i( g_textureTypeParameter, 1 );

	glColor3f( 1.0f, 1.0f, 1.0f );

	glBegin( GL_QUADS );

		glTexCoord2f( 1, 0 );
		glVertex2f( box.max.x, box.min.y );
		glTexCoord2f( 1, 1 );
		glVertex2f( box.max.x, box.max.y );
		glTexCoord2f( 0, 1 );
		glVertex2f( box.min.x, box.max.y );
		glTexCoord2f( 0, 0 );
		glVertex2f( box.min.x, box.min.y );

	glEnd();

	glPopAttrib();
}


void StandardStyle::renderLine( const IECore::LineSegment3f &line, float width, const Imath::Color4f *userColor ) const
{
	glUniform1i( g_isCurveParameter, 1 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 1 );
	glUniform1i( g_textureTypeParameter, 0 );
	glUniform1f( g_lineWidthParameter, width );

	if( userColor )
	{
		glColor( *userColor );
	}
	else
	{
		glColor( getColor( BackgroundColor ) );
	}

	V3f d = line.normalizedDirection();

	glUniform3fv( g_v0Parameter, 1, line.p0.getValue() );
	glUniform3fv( g_v1Parameter, 1, line.p1.getValue() );
	glUniform3fv( g_t0Parameter, 1, ( d ).getValue() );
	glUniform3fv( g_t1Parameter, 1, ( -d ).getValue() );

	glCallList( connectionDisplayList() );
}

void StandardStyle::setColor( Color c, Imath::Color3f v )
{
	if( m_colors[c] == v )
	{
		return;
	}

	m_colors[c] = v;
	if( c == HighlightColor )
	{
		m_highlightState->add( new IECoreGL::Color( Color4f( v[0], v[1], v[2], 1.0f ) ), /* override = */ true );
	}
	else if( c == XAxisColor || c == YAxisColor || c == ZAxisColor )
	{
		updateAxesStates();
	}

	changedSignal()( this );
}

const Imath::Color3f &StandardStyle::getColor( Color c ) const
{
	return m_colors[c];
}

void StandardStyle::setFont( TextType textType, IECoreGL::FontPtr font )
{
	if( m_fonts[textType] == font )
	{
		return;
	}
	m_fonts[textType] = font;
	changedSignal()( this );
}

const IECoreGL::Font *StandardStyle::getFont( TextType textType ) const
{
	return m_fonts[textType].get();
}

void StandardStyle::setFontScale( TextType textType, float scale )
{
	if( m_fontScales[textType] == scale )
	{
		return;
	}
	m_fontScales[textType] = scale;
	changedSignal()( this );
}

float StandardStyle::getFontScale( TextType textType ) const
{
	return m_fontScales[textType];
}

void StandardStyle::setNodeHighlightMode( NodeHighlightMode mode )
{
	if( m_nodeHighlightMode == mode )
	{
		return;
	}
	m_nodeHighlightMode = mode;
	changedSignal()( this );
}

StandardStyle::NodeHighlightMode StandardStyle::getNodeHighlightMode() const
{
	return m_nodeHighlightMode;
}

void StandardStyle::setNodeRingWidth( float width )
{
	width = std::max( 0.0f, width );
	if( m_nodeRingWidth == width )
	{
		return;
	}
	m_nodeRingWidth = width;
	changedSignal()( this );
}

float StandardStyle::getNodeRingWidth() const
{
	return m_nodeRingWidth;
}

void StandardStyle::setNodeRingOffset( float offset )
{
	offset = std::max( 0.0f, offset );
	if( m_nodeRingOffset == offset )
	{
		return;
	}
	m_nodeRingOffset = offset;
	changedSignal()( this );
}

float StandardStyle::getNodeRingOffset() const
{
	return m_nodeRingOffset;
}

void StandardStyle::setNodeFocusMode( NodeFocusMode mode )
{
	if( m_nodeFocusMode == mode )
	{
		return;
	}
	m_nodeFocusMode = mode;
	changedSignal()( this );
}

StandardStyle::NodeFocusMode StandardStyle::getNodeFocusMode() const
{
	return m_nodeFocusMode;
}

void StandardStyle::setBackdropCornerRadius( float radius )
{
	radius = std::max( 0.0f, radius );
	if( m_backdropCornerRadius == radius )
	{
		return;
	}
	m_backdropCornerRadius = radius;
	changedSignal()( this );
}

float StandardStyle::getBackdropCornerRadius() const
{
	return m_backdropCornerRadius;
}

void StandardStyle::setGraphGridVisible( bool visible )
{
	if( m_graphGridVisible == visible )
	{
		return;
	}
	m_graphGridVisible = visible;
	changedSignal()( this );
}

bool StandardStyle::getGraphGridVisible() const
{
	return m_graphGridVisible;
}

float StandardStyle::pixelSize() const
{
	return m_pixelSize;
}

void StandardStyle::setConnectionWidth( float maxWidth, float minWidth )
{
	minWidth = max( 0.0f, minWidth );
	maxWidth = max( minWidth, maxWidth );
	if( m_connectionMaxWidth == maxWidth && m_connectionMinWidth == minWidth )
	{
		return;
	}
	m_connectionMaxWidth = maxWidth;
	m_connectionMinWidth = minWidth;
	changedSignal()( this );
}

float StandardStyle::getConnectionMaxWidth() const
{
	return m_connectionMaxWidth;
}

float StandardStyle::getConnectionMinWidth() const
{
	return m_connectionMinWidth;
}

void StandardStyle::setAuxiliaryConnectionWidth( float width )
{
	width = max( 0.0f, width );
	if( m_auxiliaryConnectionWidth == width )
	{
		return;
	}
	m_auxiliaryConnectionWidth = width;
	changedSignal()( this );
}

float StandardStyle::getAuxiliaryConnectionWidth() const
{
	return m_auxiliaryConnectionWidth;
}

void StandardStyle::setConnectionDashPattern( float dashLength, float gapLength )
{
	dashLength = max( 0.0f, dashLength );
	gapLength = max( 0.0f, gapLength );
	if( m_connectionDashLength == dashLength && m_connectionGapLength == gapLength )
	{
		return;
	}
	m_connectionDashLength = dashLength;
	m_connectionGapLength = gapLength;
	changedSignal()( this );
}

float StandardStyle::getConnectionDashLength() const
{
	return m_connectionDashLength;
}

float StandardStyle::getConnectionGapLength() const
{
	return m_connectionGapLength;
}

void StandardStyle::renderConnectionInternal( const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent ) const
{
	glUniform1i( g_isCurveParameter, 1 );
	glUniform1i( g_borderParameter, 0 );
	glUniform1i( g_edgeAntiAliasingParameter, 1 );
	glUniform1i( g_textureTypeParameter, 0 );

	// To guarantee straight curve sections we add an offset when computing
	// tangents. This is done because the effective end point is slightly shifted
	// due to how we draw curves at where they hit a node.
	V3f adjustedSrcPosition( srcPosition );
	if( dstTangent == V3f( 0 ) && srcTangent != V3f( 0 ) )
	{
		adjustedSrcPosition += srcTangent * g_endPointSize;
	}

	V3f adjustedDstPosition( dstPosition );
	if( srcTangent == V3f( 0 ) && dstTangent != V3f( 0 ) )
	{
		adjustedDstPosition += dstTangent * g_endPointSize;
	}

	V3f dir = ( adjustedDstPosition - adjustedSrcPosition ).normalized();

	glUniform3fv( g_v0Parameter, 1, srcPosition.getValue() );
	glUniform3fv( g_v1Parameter, 1, dstPosition.getValue() );
	glUniform3fv( g_t0Parameter, 1, ( srcTangent != V3f( 0 ) ? srcTangent :  dir ).getValue() );
	glUniform3fv( g_t1Parameter, 1, ( dstTangent != V3f( 0 ) ? dstTangent : -dir ).getValue() );

	glUniform1f( g_endPointSizeParameter, g_endPointSize );

	glCallList( connectionDisplayList() );
}

unsigned int StandardStyle::connectionDisplayList()
{
	static unsigned int g_list;
	static bool g_initialised = false;
	if( !g_initialised )
	{
		g_list = glGenLists( 1 );

		glNewList( g_list, GL_COMPILE );

			glBegin( GL_TRIANGLE_STRIP );

				const int numSteps = 50;
				for( int i=0; i<numSteps; i++ )
				{
					float t = i / (float)( numSteps - 1 );
					glTexCoord2f( 0, t );
					glVertex3f( 0, 0, 0 );
					glTexCoord2f( 1, t );
					glVertex3f( 0, 0, 0 );
				}

			glEnd();

		glEndList();

		g_initialised = true;
	}
	return g_list;
}

void StandardStyle::renderFrameInternal( const Imath::Box2f &contents, float padding, float borderWidth, const Imath::Color3f &userColor, float ringWidth ) const
{
	Box2f b = contents;
	V2f p( padding );
	b.min -= p;
	b.max += p;

	V2f cornerSizes = p / b.size();
	glUniform1i( g_isCurveParameter, 0 );
	glUniform1i( g_borderParameter, 1 );
	glUniform2f( g_borderRadiusParameter, cornerSizes.x, cornerSizes.y );
	glUniform1f( g_borderWidthParameter, borderWidth );
	glUniform3fv( g_borderColorParameter, 1, m_colors[NodeBorderColor].getValue() );
	glUniform1f( g_ringWidthParameter, ringWidth );
	glUniform1i( g_edgeAntiAliasingParameter, 0 );
	glUniform1i( g_textureTypeParameter, 0 );

	glColor( userColor );

	glBegin( GL_QUADS );

		glTexCoord2f( 0, 0 );
		glVertex2f( b.min.x, b.min.y );
		glTexCoord2f( 0, 1 );
		glVertex2f( b.min.x, b.max.y );
		glTexCoord2f( 1, 1 );
		glVertex2f( b.max.x, b.max.y );
		glTexCoord2f( 1, 0 );
		glVertex2f( b.max.x, b.min.y );

	glEnd();

	if( ringWidth != 0.0f )
	{
		glUniform1f( g_ringWidthParameter, 0.0f );
	}
}

Imath::Color3f StandardStyle::colorForState( Color c, State s, const Imath::Color3f *userColor ) const
{
	Color3f result = userColor ? *userColor : m_colors[c];
	if( s == Style::HighlightedState )
	{
		result = m_colors[HighlightColor];
	}
	else if( s == Style::DisabledState )
	{
		const Color3f &blendColor = m_colors[DisabledBlendColor];
		if( m_nodeHighlightMode == NodeHighlightMode::Ring )
		{
			const bool isLight = luminance( m_colors[BackgroundColor] ) > 0.5f;
			// Keep inactive nodes, text, and wires clearly legible in Ring mode
			if( c == ConnectionColor )
			{
				result = lerp( result, blendColor, 0.35f );
				const float lum = luminance( result );
				if( !isLight && lum < 0.30f )
				{
					result *= 0.30f / max( lum, 1e-4f );
				}
				else if( isLight && lum > 0.64f )
				{
					result *= 0.64f / max( lum, 1e-4f );
				}
			}
			else if( c == ForegroundColor )
			{
				result = lerp( result, blendColor, 0.18f );
			}
			else
			{
				result = lerp( result, blendColor, 0.26f );
			}
		}
		else if( c == ConnectionColor )
		{
			result = lerp( result, blendColor, 0.5 ); // Desaturate 50%
			result *= ( luminance( blendColor ) + 0.05f ) / max( luminance( result ), 1e-4f ); // Fix luminance to a bit brighter than background
		}
		else if( c == ForegroundColor )
		{
			result = lerp( result, blendColor, 0.5 );
		}
		else
		{
			result = lerp( result, blendColor, 0.75 );
		}
	}

	return result;
}

void StandardStyle::updateAxesStates()
{
	auto setAxisState = [this]( Axes axes, const Color4f &c ) {
		m_axesStates[axes]->add( new IECoreGL::Color( c ), /* override = */ false );
	};

	const Color3f &x = m_colors[XAxisColor];
	const Color3f &y = m_colors[YAxisColor];
	const Color3f &z = m_colors[ZAxisColor];

	setAxisState( Style::X, Color4f( x.x, x.y, x.z, 1.0f ) );
	setAxisState( Style::Y, Color4f( y.x, y.y, y.z, 1.0f ) );
	setAxisState( Style::Z, Color4f( z.x, z.y, z.z, 1.0f ) );
	setAxisState( Style::XY, Color4f( ( x.x + y.x ) * 0.5f, ( x.y + y.y ) * 0.5f, ( x.z + y.z ) * 0.5f, 1.0f ) );
	setAxisState( Style::XZ, Color4f( ( x.x + z.x ) * 0.5f, ( x.y + z.y ) * 0.5f, ( x.z + z.z ) * 0.5f, 1.0f ) );
	setAxisState( Style::YZ, Color4f( ( y.x + z.x ) * 0.5f, ( y.y + z.y ) * 0.5f, ( y.z + z.z ) * 0.5f, 1.0f ) );
	setAxisState( Style::XYZ, Color4f( 0.8f, 0.8f, 0.8f, 0.0f ) );
}

//////////////////////////////////////////////////////////////////////////
// glsl source
//////////////////////////////////////////////////////////////////////////

static const std::string &vertexSource()
{
	// When isCurve is set, this renders a curve defined by start and end points, and start and end tangents.
	// See contrib/dd/notes/noodleShapes.svg for explanation.
	static const std::string g_vertexSource =
		""
		"#if __VERSION__ <= 120\n"
		"#define in attribute\n"
		"#define out varying\n"
		"#endif\n"
		""
		"uniform bool isCurve;"
		"uniform vec3 v0;"
		"uniform vec3 v1;"
		"uniform vec3 t0;"
		"uniform vec3 t1;"
		"uniform float endPointSize;"
		"uniform float lineWidth;"

		"out vec3 geometryP;"

		"void main()"
		"{"
		"	if( isCurve )"
		"	{"
				// Compute the largest possible end point size that doesn't create overlapping endPointCircles
		"		float a = dot( t0 - t1, t0 - t1 ) - 4.0;"
		"		float b = 2.0 *  dot( v0 - v1, t0 - t1 );"
		"		float c = dot( v0 - v1, v0 - v1 );"
		"		float maxEndPointSize = abs( a ) < 0.0001 ? abs( c / b ) : ( -b - sqrt( b * b - 4.0 * a * c ) ) / ( 2.0 * a );"
				// If the end point size would create overlapping circles, clamp it
		"		float effectiveEndPointSize = min( endPointSize, maxEndPointSize );"

		"		vec3 offsetCenter0 = v0 + effectiveEndPointSize * t0;"
		"		vec3 offsetCenter1 = v1 + effectiveEndPointSize * t1;"
		"		vec3 straight = normalize( offsetCenter0 - offsetCenter1 );"

				// The remainder of the math doesn't need to be done for both ends of the curve,
				// only the end we're on.
		"		vec3 endPoint = gl_MultiTexCoord0.y > 0.5 ? v1 : v0;"
		"		vec3 endTangent = gl_MultiTexCoord0.y > 0.5 ? t1 : t0;"
		"		vec3 straightDir = gl_MultiTexCoord0.y > 0.5 ? straight : -straight;"
		"		float t = min( gl_MultiTexCoord0.y, 1.0 - gl_MultiTexCoord0.y ) * 2.0;"

		"		vec4 camZ = gl_ModelViewMatrixInverse * vec4( 0.0, 0.0, -1.0, 0.0 );"

		"		vec3 endTangentPerp = normalize( cross( camZ.xyz, endTangent ) );"
		"		float cosAngle = dot( endTangent, straightDir );"
		"		float angle = acos( cosAngle );"

				// Calculate the radius of a circle defined by the endPoint / endTangent and the location
				// and tangent of the line between the offsetCenters
		"		float radius = effectiveEndPointSize * ( 1.0 + cosAngle ) / sqrt( 1.0 - cosAngle * cosAngle );"
		"		float bendDir = sign( dot( endTangentPerp, straightDir ) );"

		"		vec3 p = abs(cosAngle) > 0.9999 ? endPoint + 2.0 * t * effectiveEndPointSize * endTangent : endPoint + radius * ( ( 1.0 - cos( angle * t ) ) * bendDir * endTangentPerp + sin( angle * t ) * endTangent );"
		"		vec3 uTangent = ( gl_MultiTexCoord0.y > 0.5 ? 1.0 : -1.0 ) * ( abs(cosAngle) > 0.9999 ? -endTangentPerp : bendDir * normalize( p - ( endPoint + radius * bendDir * endTangentPerp) ) );"

		"		p += lineWidth * uTangent * ( gl_MultiTexCoord0.x - 0.5 );"

		"		gl_Position = gl_ProjectionMatrix * gl_ModelViewMatrix * vec4( p, 1 );"
		"	}"
		"	else"
		"	{"
		"		gl_Position = gl_ProjectionMatrix * gl_ModelViewMatrix * gl_Vertex;"
		"	}"
		"	gl_FrontColor = gl_Color;"
		"	gl_BackColor = gl_Color;"
		"	gl_TexCoord[0] = gl_MultiTexCoord0;"
		"	geometryP = gl_Position.xyz;"
		"}";

	return g_vertexSource;
}

static const std::string &fragmentSource()
{

	static std::string g_fragmentSource;
	if( g_fragmentSource.empty() )
	{

		g_fragmentSource =

		"#include \"IECoreGL/FilterAlgo.h\"\n"
		"#include \"IECoreGL/ColorAlgo.h\"\n"

		"uniform bool border;"
		"uniform vec2 borderRadius;"
		"uniform float borderWidth;"
		"uniform vec3 borderColor;"
		"uniform float ringWidth;"

		"uniform bool edgeAntiAliasing;"
		"uniform float dashLength;"
		"uniform float gapLength;"
		"uniform float curveLength;"

		"uniform int textureType;"
		"uniform sampler2D texture;\n"

		"#if __VERSION__ >= 330\n"

		"uniform uint ieCoreGLNameIn;\n"
		"in vec3 geometryP;\n"
		"layout( location=0 ) out vec4 outColor;\n"
		"layout( location=1 ) out uint ieCoreGLNameOut;\n"
		"layout( location=2 ) out vec4 ieCoreGLCameraDepth;\n"
		"#define OUTCOLOR outColor\n"

		"#else\n"

		"#define OUTCOLOR gl_FragColor\n"

		"#endif\n"

		"void main()"
		"{"
		"	OUTCOLOR = gl_Color;"

		"	if( border )"
		"	{"
		"		vec2 v = max( borderRadius - gl_TexCoord[0].xy, vec2( 0.0 ) ) + max( gl_TexCoord[0].xy - vec2( 1.0 ) + borderRadius, vec2( 0.0 ) );"
		"		v /= borderRadius;"
		"		float r = length( v );"

		"		if( borderWidth != 0.0 )"
		"		{"
		"			OUTCOLOR = mix( OUTCOLOR, vec4( borderColor, OUTCOLOR.a ), ieFilteredStep( 1.0 - borderWidth, r ) );"
		"		}"
		"		if( ringWidth > 0.0 )"
		"		{"
		"			OUTCOLOR.a *= ieFilteredStep( 1.0 - ringWidth, r );"
		"		}"
		"		OUTCOLOR.a *= ( 1.0 - ieFilteredStep( 1.0, r ) );"
		"	}"

		"	if( edgeAntiAliasing )"
		"	{"
		"		OUTCOLOR.a *= ieFilteredPulse( 0.2, 0.8, gl_TexCoord[0].x );"
		"		if( dashLength > 0.0 )"
		"		{"
		"			float period = dashLength + gapLength;"
		"			float phase = mod( gl_TexCoord[0].y * curveLength, period );"
		"			OUTCOLOR.a *= ( 1.0 - ieFilteredStep( dashLength, phase ) );"
		"		}"
		"	}"

		/// \todo Deal with all colourspace nonsense outside of the shader. Ideally the shader would accept only linear"
		/// textures and output only linear data."

		"	if( textureType==1 )"
		"	{"
		"		OUTCOLOR = texture2D( texture, gl_TexCoord[0].xy );"
		"		if( OUTCOLOR.a != 0.0 )"
		"		{"
		"			OUTCOLOR = vec4( OUTCOLOR.a * ieLinToSRGB( OUTCOLOR.r / OUTCOLOR.a ), OUTCOLOR.a * ieLinToSRGB( OUTCOLOR.g / OUTCOLOR.a ), OUTCOLOR.a * ieLinToSRGB( OUTCOLOR.b / OUTCOLOR.a ), OUTCOLOR.a );"
		"		}"
		"		else"
		"		{"
		"			OUTCOLOR = vec4( ieLinToSRGB( OUTCOLOR.r ), ieLinToSRGB( OUTCOLOR.g ), ieLinToSRGB( OUTCOLOR.b ), OUTCOLOR.a );"
		"		}"
		"	}"
		"	else if( textureType==2 )"
		"	{"
		"		OUTCOLOR = vec4( OUTCOLOR.rgb, OUTCOLOR.a * texture2D( texture, gl_TexCoord[0].xy ).a );"
		"	}\n"

		"	if( OUTCOLOR.a == 0.0 )"
		"	{"
		"		discard;"
		"	}\n"

		"#if __VERSION__ >= 330\n"
		"	ieCoreGLNameOut = ieCoreGLNameIn;\n"
		"	ieCoreGLCameraDepth = vec4( -geometryP.z, -geometryP.z, -geometryP.z, 1 );\n"
		"#endif\n"
		"}";

		if( glslVersion() >= 330 )
		{
			// the __VERSION__ define is a workaround for the fact that cortex's source preprocessing doesn't
			// define it correctly in the same way as the OpenGL shader preprocessing would.
			g_fragmentSource = "#version 330 compatibility\n #define __VERSION__ 330\n\n" + g_fragmentSource;
		}
	}

	return g_fragmentSource;
}

int StandardStyle::g_borderParameter;
int StandardStyle::g_borderRadiusParameter;
int StandardStyle::g_borderWidthParameter;
int StandardStyle::g_borderColorParameter;
int StandardStyle::g_ringWidthParameter;
int StandardStyle::g_edgeAntiAliasingParameter;
int StandardStyle::g_textureParameter;
int StandardStyle::g_textureTypeParameter;
int StandardStyle::g_isCurveParameter;
int StandardStyle::g_endPointSizeParameter;
int StandardStyle::g_v0Parameter;
int StandardStyle::g_v1Parameter;
int StandardStyle::g_t0Parameter;
int StandardStyle::g_t1Parameter;
int StandardStyle::g_lineWidthParameter;
int StandardStyle::g_dashLengthParameter;
int StandardStyle::g_gapLengthParameter;
int StandardStyle::g_curveLengthParameter;

IECoreGL::Shader *StandardStyle::shader()
{

	static ShaderPtr g_shader = nullptr;

	if( !g_shader )
	{
		g_shader = ShaderLoader::defaultShaderLoader()->create( vertexSource(), "", fragmentSource() );
		g_borderParameter = g_shader->uniformParameter( "border" )->location;
		g_borderRadiusParameter = g_shader->uniformParameter( "borderRadius" )->location;
		g_borderWidthParameter = g_shader->uniformParameter( "borderWidth" )->location;
		g_borderColorParameter = g_shader->uniformParameter( "borderColor" )->location;
		g_ringWidthParameter = g_shader->uniformParameter( "ringWidth" )->location;
		g_edgeAntiAliasingParameter = g_shader->uniformParameter( "edgeAntiAliasing" )->location;
		g_textureParameter = g_shader->uniformParameter( "texture" )->location;
		g_textureTypeParameter = g_shader->uniformParameter( "textureType" )->location;
		g_isCurveParameter = g_shader->uniformParameter( "isCurve" )->location;
		g_endPointSizeParameter = g_shader->uniformParameter( "endPointSize" )->location;
		g_v0Parameter = g_shader->uniformParameter( "v0" )->location;
		g_v1Parameter = g_shader->uniformParameter( "v1" )->location;
		g_t0Parameter = g_shader->uniformParameter( "t0" )->location;
		g_t1Parameter = g_shader->uniformParameter( "t1" )->location;
		g_lineWidthParameter = g_shader->uniformParameter( "lineWidth" )->location;
		g_dashLengthParameter = g_shader->uniformParameter( "dashLength" )->location;
		g_gapLengthParameter = g_shader->uniformParameter( "gapLength" )->location;
		g_curveLengthParameter = g_shader->uniformParameter( "curveLength" )->location;
	}

	return g_shader.get();
}
