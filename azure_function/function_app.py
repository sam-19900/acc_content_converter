import azure.functions as func
import logging
import json
import sys
import os

# Add parent directory to path to import converter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from converter import ACCToLiquidConverter

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

@app.route(route="convert", methods=["POST"])
def convert_template(req: func.HttpRequest) -> func.HttpResponse:
    """
    Azure Function to convert ACC templates to Braze LIQUID.
    
    Request body:
    {
        "content": "<HTML content with ACC scriptlets>"
    }
    
    Response:
    {
        "success": true,
        "converted": "<HTML with LIQUID syntax>",
        "changes_count": 5,
        "log": [...]
    }
    """
    logging.info('ACC to LIQUID conversion function triggered')
    
    try:
        # Parse request body
        req_body = req.get_json()
        
        if not req_body or 'content' not in req_body:
            return func.HttpResponse(
                json.dumps({
                    'success': False,
                    'error': 'Missing required field: content'
                }),
                mimetype="application/json",
                status_code=400
            )
        
        content = req_body['content']
        
        # Initialize converter
        converter = ACCToLiquidConverter()
        
        # Perform conversion
        result = converter.convert(content)
        
        # Prepare response
        response = {
            'success': True,
            'original': result['original'],
            'converted': result['converted'],
            'changes_count': result['changes_count'],
            'log': result['log']
        }
        
        logging.info(f'Conversion completed: {result["changes_count"]} changes')
        
        return func.HttpResponse(
            json.dumps(response),
            mimetype="application/json",
            status_code=200
        )
        
    except ValueError as e:
        logging.error(f'Invalid JSON in request: {str(e)}')
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': 'Invalid JSON in request body'
            }),
            mimetype="application/json",
            status_code=400
        )
    
    except Exception as e:
        logging.error(f'Conversion error: {str(e)}')
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': str(e)
            }),
            mimetype="application/json",
            status_code=500
        )


@app.route(route="batch-convert", methods=["POST"])
def batch_convert_templates(req: func.HttpRequest) -> func.HttpResponse:
    """
    Azure Function to batch convert multiple templates.
    
    Request body:
    {
        "templates": [
            {"id": "tpl_001", "content": "<HTML...>"},
            {"id": "tpl_002", "content": "<HTML...>"}
        ]
    }
    
    Response:
    {
        "success": true,
        "results": [...]
    }
    """
    logging.info('Batch conversion function triggered')
    
    try:
        req_body = req.get_json()
        
        if not req_body or 'templates' not in req_body:
            return func.HttpResponse(
                json.dumps({
                    'success': False,
                    'error': 'Missing required field: templates'
                }),
                mimetype="application/json",
                status_code=400
            )
        
        templates = req_body['templates']
        converter = ACCToLiquidConverter()
        
        results = []
        
        for template in templates:
            try:
                template_id = template.get('id', 'unknown')
                content = template.get('content', '')
                
                result = converter.convert(content)
                
                results.append({
                    'template_id': template_id,
                    'success': True,
                    'converted': result['converted'],
                    'changes_count': result['changes_count']
                })
                
            except Exception as e:
                results.append({
                    'template_id': template.get('id', 'unknown'),
                    'success': False,
                    'error': str(e)
                })
        
        response = {
            'success': True,
            'total': len(templates),
            'successful': sum(1 for r in results if r['success']),
            'failed': sum(1 for r in results if not r['success']),
            'results': results
        }
        
        logging.info(f'Batch conversion completed: {response["successful"]}/{response["total"]} successful')
        
        return func.HttpResponse(
            json.dumps(response),
            mimetype="application/json",
            status_code=200
        )
        
    except Exception as e:
        logging.error(f'Batch conversion error: {str(e)}')
        return func.HttpResponse(
            json.dumps({
                'success': False,
                'error': str(e)
            }),
            mimetype="application/json",
            status_code=500
        )


@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """
    Health check endpoint.
    """
    return func.HttpResponse(
        json.dumps({
            'status': 'healthy',
            'service': 'ACC to Braze Conversion Function'
        }),
        mimetype="application/json",
        status_code=200
    )
